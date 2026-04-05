from fastapi import APIRouter, Request, Query
from app.controllers.dashboard_controller import get_dashboard
from app.services.llm.factory import get_llm_service

router = APIRouter()
llm    = get_llm_service()


def db(request: Request):
    return request.app.state.db


@router.get("/dashboard")
async def dashboard(
    request:          Request,
    with_suggestions: bool = Query(False),
):
    return await get_dashboard(
        db               = db(request),
        llm              = llm,
        with_suggestions = with_suggestions,
    )