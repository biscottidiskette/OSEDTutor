import json
import re
from fastapi import HTTPException
from datetime import datetime, timezone
from app.services.db.base import DatabaseService
from app.services.llm.base import LLMService
from app.services.srs import compute_next
from app.prompts.grader import GRADER_SYSTEM_PROMPT, build_grader_prompt
from app.prompts.assignment import ASSIGNMENT_SYSTEM_PROMPT, build_assignment_prompt
from app.models.lesson import GradeResponse


def _parse_json_response(raw: str) -> dict:
    """
    Robustly parse JSON from LLM response.
    Local and remote models sometimes wrap JSON in markdown fences.
    """
    cleaned = re.sub(r"```(?:json)?", "", raw).strip()
    match   = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if not match:
        raise ValueError(f"No JSON object found in response: {raw[:200]}")
    return json.loads(match.group())


async def generate_assignment(
    lesson_id: int,
    db:        DatabaseService,
    llm:       LLMService,
) -> dict:
    """
    Generate a practical assignment for a lesson and cache it.
    Returns the assignment type and prompt.
    """
    row = await db.fetchone("""
        SELECT l.id, l.title, l.content, l.assignment_type, l.assignment_prompt,
               d.name as domain_name
        FROM lessons l
        JOIN domains d ON d.id = l.domain_id
        WHERE l.id = ?
    """, (lesson_id,))

    if not row:
        raise HTTPException(status_code=404, detail="Lesson not found")

    if not row["content"]:
        raise HTTPException(
            status_code=400,
            detail="Generate the lesson content first before creating an assignment."
        )

    # Serve from cache
    if row["assignment_prompt"] and row["assignment_type"]:
        return {
            "assignment_type":   row["assignment_type"],
            "assignment_prompt": row["assignment_prompt"],
        }

    # Generate via LLM
    user_prompt = build_assignment_prompt(
        domain_name    = row["domain_name"],
        lesson_title   = row["title"],
        lesson_content = row["content"],
    )

    raw = await llm.complete(ASSIGNMENT_SYSTEM_PROMPT, user_prompt)

    try:
        parsed            = _parse_json_response(raw)
        assignment_type   = str(parsed["type"])
        assignment_prompt = str(parsed["prompt"])
        expected_elements = list(parsed.get("expected_elements", []))
    except (ValueError, KeyError, json.JSONDecodeError) as e:
        raise HTTPException(
            status_code=502,
            detail=f"Assignment generator returned unparseable response: {e}"
        )

    # Cache it
    await db.execute("""
        UPDATE lessons
        SET assignment_type = ?, assignment_prompt = ?
        WHERE id = ?
    """, (assignment_type, assignment_prompt, lesson_id))

    # Store expected_elements in a separate pass for grader use
    # We embed them in the prompt for now — could be a separate column later
    full_prompt_with_elements = json.dumps({
        "prompt":            assignment_prompt,
        "expected_elements": expected_elements,
    })
    await db.execute("""
        UPDATE lessons SET assignment_prompt = ? WHERE id = ?
    """, (full_prompt_with_elements, lesson_id))

    return {
        "assignment_type":   assignment_type,
        "assignment_prompt": assignment_prompt,
        "expected_elements": expected_elements,
    }


async def submit_assignment(
    lesson_id: int,
    answer:    str,
    db:        DatabaseService,
    grader:    LLMService,
) -> GradeResponse:

    row = await db.fetchone("""
        SELECT l.id, l.title, l.content, l.assignment_type, l.assignment_prompt,
               d.name as domain_name,
               ls.interval_days, ls.ease_factor, ls.review_count
        FROM lessons l
        JOIN domains d ON d.id = l.domain_id
        LEFT JOIN lesson_status ls ON ls.lesson_id = l.id
        WHERE l.id = ?
    """, (lesson_id,))

    if not row:
        raise HTTPException(status_code=404, detail="Lesson not found")

    if not row["content"]:
        raise HTTPException(status_code=400, detail="Lesson not generated yet.")

    if not row["assignment_prompt"]:
        raise HTTPException(
            status_code=400,
            detail="Assignment not generated yet. Load the lesson first."
        )

    # Parse stored assignment JSON
    try:
        assignment_data    = json.loads(row["assignment_prompt"])
        assignment_prompt  = assignment_data["prompt"]
        expected_elements  = assignment_data.get("expected_elements", [])
    except (json.JSONDecodeError, KeyError):
        # Fallback if stored as plain string (legacy)
        assignment_prompt  = row["assignment_prompt"]
        expected_elements  = []

    grader_prompt = build_grader_prompt(
        domain_name        = row["domain_name"],
        lesson_title       = row["title"],
        lesson_content     = row["content"],
        assignment_type    = row["assignment_type"] or "script",
        assignment_prompt  = assignment_prompt,
        expected_elements  = expected_elements,
        student_answer     = answer,
    )

    raw_response = await grader.complete(GRADER_SYSTEM_PROMPT, grader_prompt)

    try:
        parsed   = _parse_json_response(raw_response)
        grade    = float(parsed["grade"])
        feedback = str(parsed["feedback"])
        gaps     = list(parsed.get("gaps", []))
    except (ValueError, KeyError, json.JSONDecodeError) as e:
        raise HTTPException(
            status_code=502,
            detail=f"Grader returned unparseable response: {e}"
        )

    srs = compute_next(
        grade            = grade,
        current_interval = row["interval_days"] or 1.0,
        current_ease     = row["ease_factor"]   or 2.5,
        review_count     = row["review_count"]  or 0,
    )

    await db.execute("""
        INSERT INTO assignment_submissions
            (lesson_id, answer, grade, feedback, gaps)
        VALUES (?, ?, ?, ?, ?)
    """, (lesson_id, answer, grade, feedback, json.dumps(gaps)))

    await db.execute("""
        UPDATE lesson_status
        SET status        = ?,
            interval_days = ?,
            ease_factor   = ?,
            due_at        = ?,
            review_count  = review_count + 1,
            last_grade    = ?,
            updated_at    = ?
        WHERE lesson_id = ?
    """, (
        srs.status,
        srs.interval_days,
        srs.ease_factor,
        srs.due_at.isoformat(),
        grade,
        datetime.now(timezone.utc).isoformat(),
        lesson_id,
    ))

    return GradeResponse(
        grade         = grade,
        feedback      = feedback,
        gaps          = gaps,
        status        = srs.status,
        interval_days = srs.interval_days,
        due_at        = srs.due_at,
    )


async def get_due_lessons(db: DatabaseService) -> list[dict]:
    now = datetime.now(timezone.utc).isoformat()
    return await db.fetchall("""
        SELECT l.id, l.title, l.domain_id, d.name as domain_name,
               ls.status, ls.due_at, ls.interval_days, ls.review_count
        FROM lessons l
        JOIN domains d ON d.id = l.domain_id
        JOIN lesson_status ls ON ls.lesson_id = l.id
        WHERE ls.status != 'todo'
          AND (ls.due_at IS NULL OR ls.due_at <= ?)
        ORDER BY ls.due_at ASC
    """, (now,))