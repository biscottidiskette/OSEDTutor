from fastapi import APIRouter, Request
from app.controllers.assignment_controller import submit_assignment, get_due_lessons
from app.models.lesson import AssignmentSubmission
from app.services.llm.factory import get_grader_service

router = APIRouter()
grader = get_grader_service()


def db(request: Request):
    return request.app.state.db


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