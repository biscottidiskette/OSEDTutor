from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from app.controllers.chat_controller import (
    get_chat_history, chat, save_assistant_message
)
from app.models.chat import ChatRequest
from app.services.llm.factory import get_llm_service

router = APIRouter()
llm    = get_llm_service()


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
        messages = history + [{"role": "user", "content": body.message}]

        # No await — async_generator is iterated directly
        async for chunk in llm.stream_with_history(system_prompt, messages):
            collected.append(chunk)
            yield chunk

        await save_assistant_message(session_id, "".join(collected), db(request))

    return StreamingResponse(streamer(), media_type="text/plain")