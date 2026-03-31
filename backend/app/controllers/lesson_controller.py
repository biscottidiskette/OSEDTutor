from fastapi import HTTPException
from app.services.db.base import DatabaseService
from app.services.llm.base import LLMService
from app.models.lesson import LessonResponse
from app.prompts.lesson import LESSON_SYSTEM_PROMPT, build_lesson_prompt
from datetime import datetime, timezone
from typing import AsyncIterator


async def list_lessons(domain_id: int, db: DatabaseService) -> list[LessonResponse]:
    # Verify domain exists
    domain = await db.fetchone("SELECT id FROM domains WHERE id = ?", (domain_id,))
    if not domain:
        raise HTTPException(status_code=404, detail="Domain not found")

    rows = await db.fetchall("""
        SELECT l.*, COALESCE(ls.status, 'todo') as status
        FROM lessons l
        LEFT JOIN lesson_status ls ON ls.lesson_id = l.id
        WHERE l.domain_id = ?
        ORDER BY l.sort_order ASC
    """, (domain_id,))
    return [LessonResponse(**r) for r in rows]


async def get_lesson(lesson_id: int, db: DatabaseService) -> LessonResponse:
    row = await db.fetchone("""
        SELECT l.*, COALESCE(ls.status, 'todo') as status
        FROM lessons l
        LEFT JOIN lesson_status ls ON ls.lesson_id = l.id
        WHERE l.id = ?
    """, (lesson_id,))
    if not row:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return LessonResponse(**row)


async def generate_lesson_content(
    lesson_id: int,
    db: DatabaseService,
    llm: LLMService,
    force_regenerate: bool = False,
    augment_context: str | None = None,
) -> AsyncIterator[str]:
    """
    Streams lesson content from the LLM.
    Serves from cache unless force_regenerate=True or content is None.
    After streaming, the caller is responsible for caching via save_lesson_content().
    """
    lesson_row = await db.fetchone("""
        SELECT l.*, d.name as domain_name
        FROM lessons l
        JOIN domains d ON d.id = l.domain_id
        WHERE l.id = ?
    """, (lesson_id,))

    if not lesson_row:
        raise HTTPException(status_code=404, detail="Lesson not found")

    # Serve from cache if available and not forcing regeneration
    if lesson_row["content"] and not force_regenerate and not augment_context:
        async def cached() -> AsyncIterator[str]:
            yield lesson_row["content"]
        return cached()

    user_prompt = build_lesson_prompt(
        domain_name=lesson_row["domain_name"],
        lesson_title=lesson_row["title"],
        augment_context=augment_context,
    )

    return llm.stream(LESSON_SYSTEM_PROMPT, user_prompt)


async def save_lesson_content(
    lesson_id: int, content: str, db: DatabaseService
) -> None:
    await db.execute("""
        UPDATE lessons SET content = ?, cached_at = ?
        WHERE id = ?
    """, (content, datetime.now(timezone.utc).isoformat(), lesson_id))