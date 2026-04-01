from fastapi import HTTPException
from app.services.db.base import DatabaseService
from app.services.llm.base import LLMService
from app.prompts.chat import build_chat_system_prompt
from app.models.chat import ChatHistoryResponse, ChatMessage
from typing import AsyncIterator


async def _get_or_create_session(lesson_id: int, db: DatabaseService) -> int:
    row = await db.fetchone(
        "SELECT id FROM chat_sessions WHERE lesson_id = ?", (lesson_id,)
    )
    if row:
        return row["id"]
    cursor = await db.execute(
        "INSERT INTO chat_sessions (lesson_id) VALUES (?)", (lesson_id,)
    )
    return cursor.lastrowid


async def get_chat_history(
    lesson_id: int,
    db: DatabaseService,
) -> ChatHistoryResponse:
    lesson = await db.fetchone("SELECT id FROM lessons WHERE id = ?", (lesson_id,))
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    session_id = await _get_or_create_session(lesson_id, db)

    rows = await db.fetchall("""
        SELECT role, content, created_at
        FROM chat_messages
        WHERE session_id = ?
        ORDER BY created_at ASC
    """, (session_id,))

    return ChatHistoryResponse(
        session_id = session_id,
        messages   = [ChatMessage(**r) for r in rows],
    )


async def chat(
    lesson_id: int,
    message:   str,
    db:        DatabaseService,
    llm:       LLMService,
) -> AsyncIterator[str]:
    # Fetch lesson + domain for context
    row = await db.fetchone("""
        SELECT l.id, l.title, l.content,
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
            detail="Generate the lesson content first before using chat."
        )

    session_id = await _get_or_create_session(lesson_id, db)

    # Persist user message
    await db.execute("""
        INSERT INTO chat_messages (session_id, role, content)
        VALUES (?, 'user', ?)
    """, (session_id, message))

    # Build message history for LLM context
    history = await db.fetchall("""
        SELECT role, content FROM chat_messages
        WHERE session_id = ?
        ORDER BY created_at ASC
    """, (session_id,))

    system_prompt = build_chat_system_prompt(
        domain_name    = row["domain_name"],
        lesson_title   = row["title"],
        lesson_content = row["content"] or "",
    )

    # Format history as LLM messages — exclude the message we just inserted
    # since we pass it separately as the final user turn
    llm_messages = []
    for h in history[:-1]:  # all except the last (just inserted user message)
        llm_messages.append({"role": h["role"], "content": h["content"]})

    return llm_messages, system_prompt, session_id


async def save_assistant_message(
    session_id: int,
    content:    str,
    db:         DatabaseService,
) -> None:
    await db.execute("""
        INSERT INTO chat_messages (session_id, role, content)
        VALUES (?, 'assistant', ?)
    """, (session_id, content))