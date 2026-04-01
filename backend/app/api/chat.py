from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from app.controllers.chat_controller import (
    get_chat_history, chat, save_assistant_message
)
from app.models.chat import ChatRequest
from app.services.llm.factory import get_llm_service
import json

router   = APIRouter()
llm      = get_llm_service()


def db(request: Request):
    return request.app.state.db


@router.get("/lessons/{lesson_id}/chat")
async def get_history(lesson_id: int, request: Request):
    return await get_chat_history(lesson_id, db(request))


@router.post("/lessons/{lesson_id}/chat")
async def post_chat(
    lesson_id: int,
    body:      ChatRequest,
    request:   Request,
):
    history, system_prompt, session_id = await chat(
        lesson_id = lesson_id,
        message   = body.message,
        db        = db(request),
        llm       = llm,
    )

    collected = []

    async def streamer():
        # Build full messages list: history + current user message
        messages = history + [{"role": "user", "content": body.message}]

        # Stream using multi-turn history
        stream = await llm.stream_with_history(system_prompt, messages)
        async for chunk in stream:
            collected.append(chunk)
            yield chunk

        # Persist assistant response after stream completes
        await save_assistant_message(session_id, "".join(collected), db(request))

    return StreamingResponse(streamer(), media_type="text/plain")