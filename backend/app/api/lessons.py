from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from app.controllers.lesson_controller import (
    list_lessons, get_lesson,
    generate_lesson_content, save_lesson_content,
)
from app.models.lesson import LessonGenerateRequest
from app.services.llm.factory import get_llm_service

router = APIRouter()
llm = get_llm_service()


def db(request: Request):
    return request.app.state.db


@router.get("/domains/{domain_id}/lessons")
async def get_lessons(domain_id: int, request: Request):
    return await list_lessons(domain_id, db(request))


@router.get("/lessons/{lesson_id}")
async def get_one_lesson(lesson_id: int, request: Request):
    return await get_lesson(lesson_id, db(request))


@router.post("/lessons/{lesson_id}/generate")
async def generate_lesson(
    lesson_id: int,
    body: LessonGenerateRequest,
    request: Request,
):
    collected = []

    async def streamer():
        gen = await generate_lesson_content(
            lesson_id=lesson_id,
            db=db(request),
            llm=llm,
            force_regenerate=body.force_regenerate,
        )
        async for chunk in gen:
            collected.append(chunk)
            yield chunk
        # Cache after stream completes
        await save_lesson_content(lesson_id, "".join(collected), db(request))

    return StreamingResponse(streamer(), media_type="text/plain")