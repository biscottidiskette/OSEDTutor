import json
import re
from fastapi import HTTPException
from datetime import datetime, timezone
from app.services.db.base import DatabaseService
from app.services.llm.base import LLMService
from app.services.srs import compute_next
from app.prompts.grader import GRADER_SYSTEM_PROMPT, build_grader_prompt
from app.models.lesson import GradeResponse


def _parse_grade_response(raw: str) -> dict:
    """
    Robustly parse JSON from LLM response.
    Local models sometimes wrap JSON in markdown fences.
    """
    # Strip markdown code fences if present
    cleaned = re.sub(r"```(?:json)?", "", raw).strip()

    # Find the first { ... } block
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if not match:
        raise ValueError(f"No JSON object found in grader response: {raw[:200]}")

    return json.loads(match.group())


async def submit_assignment(
    lesson_id: int,
    answer:    str,
    db:        DatabaseService,
    grader:    LLMService,
) -> GradeResponse:

    # Fetch lesson + domain info
    row = await db.fetchone("""
        SELECT l.id, l.title, l.content, l.domain_id,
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
        raise HTTPException(
            status_code=400,
            detail="Lesson has not been generated yet. Generate it first."
        )

    # Grade with local LLM
    prompt = build_grader_prompt(
        domain_name    = row["domain_name"],
        lesson_title   = row["title"],
        lesson_content = row["content"],
        student_answer = answer,
    )

    raw_response = await grader.complete(GRADER_SYSTEM_PROMPT, prompt)

    try:
        parsed = _parse_grade_response(raw_response)
        grade    = float(parsed["grade"])
        feedback = str(parsed["feedback"])
        gaps     = list(parsed.get("gaps", []))
    except (ValueError, KeyError, json.JSONDecodeError) as e:
        raise HTTPException(
            status_code=502,
            detail=f"Grader returned unparseable response: {e}"
        )

    # Compute next SRS interval
    srs = compute_next(
        grade            = grade,
        current_interval = row["interval_days"] or 1.0,
        current_ease     = row["ease_factor"]   or 2.5,
        review_count     = row["review_count"]  or 0,
    )

    # Persist grade + new SRS state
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
    """Return all lessons currently due for review."""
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