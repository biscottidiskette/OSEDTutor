from fastapi import APIRouter, Request
from app.controllers.assignment_controller import (
    generate_assignment, submit_assignment, get_due_lessons
)
from app.models.lesson import AssignmentSubmission
from app.services.llm.factory import get_llm_service, get_grader_service

router = APIRouter()
llm    = get_llm_service()
grader = get_grader_service()


def db(request: Request):
    return request.app.state.db


@router.get("/lessons/{lesson_id}/assignment")
async def get_assignment(lesson_id: int, request: Request):
    return await generate_assignment(lesson_id, db(request), llm)


@router.post("/lessons/{lesson_id}/submit")
async def submit(
    lesson_id: int,
    body:      AssignmentSubmission,
    request:   Request,
):
    return await submit_assignment(
        lesson_id = lesson_id,
        answer    = body.answer,
        db        = db(request),
        grader    = grader,
    )


@router.get("/lessons/due")
async def due_lessons(request: Request):
    return await get_due_lessons(db(request))