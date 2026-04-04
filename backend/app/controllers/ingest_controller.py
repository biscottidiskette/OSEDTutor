from fastapi import HTTPException
from app.services.db.base import DatabaseService
from app.services.llm.base import LLMService
from app.services.ingest.pdf_chunker import chunk_by_headings, extract_all_text
from app.services.ingest.html_extractor import clean_html
from app.services.ingest.smart_chunker import smart_chunk
from app.prompts.augment import AUGMENT_SYSTEM_PROMPT, build_augment_prompt
from datetime import datetime, timezone
from typing import AsyncIterator


async def _augment_lesson(
    lesson_id:   int,
    new_context: str,
    db:          DatabaseService,
    llm:         LLMService,
) -> str:
    """Regenerate a lesson with new context and cache the result."""
    row = await db.fetchone("""
        SELECT l.id, l.title, l.content,
               d.name as domain_name
        FROM lessons l
        JOIN domains d ON d.id = l.domain_id
        WHERE l.id = ?
    """, (lesson_id,))

    if not row:
        raise HTTPException(status_code=404, detail=f"Lesson {lesson_id} not found")

    prompt = build_augment_prompt(
        domain_name     = row["domain_name"],
        lesson_title    = row["title"],
        current_content = row["content"] or "",
        new_context     = new_context,
    )

    improved = await llm.complete(AUGMENT_SYSTEM_PROMPT, prompt)

    await db.execute("""
        UPDATE lessons SET content = ?, cached_at = ?,
               assignment_prompt = NULL, assignment_type = NULL
        WHERE id = ?
    """, (improved, datetime.now(timezone.utc).isoformat(), lesson_id))

    return improved


async def ingest_class_pdf(
    domain_id:  int,
    pdf_bytes:  bytes,
    db:         DatabaseService,
    llm:        LLMService,
) -> dict:
    """
    Ingest a class PDF for a specific domain.
    Chunks by lesson titles, augments each matching lesson.
    """
    domain = await db.fetchone(
        "SELECT id, name FROM domains WHERE id = ?", (domain_id,)
    )
    if not domain:
        raise HTTPException(status_code=404, detail="Domain not found")

    lessons = await db.fetchall(
        "SELECT id, title FROM lessons WHERE domain_id = ? ORDER BY sort_order ASC",
        (domain_id,),
    )
    if not lessons:
        raise HTTPException(status_code=404, detail="No lessons found for this domain")

    headings = [l["title"] for l in lessons]
    chunks   = chunk_by_headings(pdf_bytes, headings)

    if not chunks:
        # Fallback — no headings matched, use full text split across all lessons
        full_text = extract_all_text(pdf_bytes)
        per_lesson = len(full_text) // len(lessons)
        chunks_text = [
            full_text[i * per_lesson:(i + 1) * per_lesson]
            for i in range(len(lessons))
        ]
        updated = 0
        for lesson, text in zip(lessons, chunks_text):
            if text.strip():
                await _augment_lesson(lesson["id"], text, db, llm)
                updated += 1
        return {"updated_lessons": updated, "method": "full_text_fallback"}

    # Match chunks to lessons by heading similarity
    updated = 0
    for chunk in chunks:
        # Find the best matching lesson
        best_lesson = None
        best_score  = 0
        for lesson in lessons:
            # Simple overlap score
            chunk_words  = set(chunk.heading.lower().split())
            lesson_words = set(lesson["title"].lower().split())
            score        = len(chunk_words & lesson_words)
            if score > best_score:
                best_score  = score
                best_lesson = lesson

        if best_lesson and chunk.content.strip():
            await _augment_lesson(best_lesson["id"], chunk.content, db, llm)
            updated += 1

    return {"updated_lessons": updated, "method": "heading_match"}


async def ingest_html(
    lesson_id: int,
    html:      str,
    db:        DatabaseService,
    llm:       LLMService,
) -> dict:
    """Ingest pasted HTML for a specific lesson."""
    clean = clean_html(html)
    if len(clean) < 100:
        raise HTTPException(status_code=400, detail="Extracted text too short — check your HTML")

    await _augment_lesson(lesson_id, clean, db, llm)
    return {"updated": True, "chars_ingested": len(clean)}


async def ingest_book_pdf(
    domain_id: int,
    pdf_bytes: bytes,
    db:        DatabaseService,
    llm:       LLMService,
) -> AsyncIterator[str]:
    """
    Ingest a full book PDF using smart chunking.
    Each chunk is matched to the most relevant lesson via LLM.
    Yields progress updates as server-sent events.
    """
    domain = await db.fetchone(
        "SELECT id, name FROM domains WHERE id = ?", (domain_id,)
    )
    if not domain:
        raise HTTPException(status_code=404, detail="Domain not found")

    lessons = await db.fetchall(
        "SELECT id, title FROM lessons WHERE domain_id = ? ORDER BY sort_order ASC",
        (domain_id,),
    )

    full_text = extract_all_text(pdf_bytes, max_chars=120000)
    chunks    = smart_chunk(full_text, max_tokens=3000, overlap_tokens=200)

    lesson_titles = "\n".join(f"- {l['title']}" for l in lessons)

    async def streamer():
        yield f"Extracted {len(chunks)} chunks from PDF\n"

        for chunk in chunks:
            # Ask LLM which lesson this chunk is most relevant to
            router_prompt = f"""Given these lessons in a domain called "{domain['name']}":
{lesson_titles}

Which single lesson title is most relevant to this text excerpt?
Respond with ONLY the exact lesson title, nothing else.

Text excerpt:
{chunk.content[:1500]}"""

            matched_title = await llm.complete(
                "You are a curriculum organiser. Respond with only the exact lesson title.",
                router_prompt,
            )
            matched_title = matched_title.strip().strip('"').strip("'")

            # Find the lesson
            best_lesson = None
            best_score  = 0
            for lesson in lessons:
                score = sum(
                    1 for w in matched_title.lower().split()
                    if w in lesson["title"].lower()
                )
                if score > best_score:
                    best_score  = score
                    best_lesson = lesson

            if best_lesson and chunk.content.strip():
                yield f"Augmenting: {best_lesson['title']}\n"
                await _augment_lesson(best_lesson["id"], chunk.content, db, llm)
            else:
                yield f"Skipped chunk {chunk.index} (no match)\n"

        yield "Done\n"

    return streamer()