from fastapi import APIRouter, Request, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from app.controllers.ingest_controller import (
    ingest_class_pdf, ingest_html, ingest_book_pdf
)
from app.services.llm.factory import get_llm_service
from app.models.ingest import HTMLIngestRequest

router = APIRouter()
llm    = get_llm_service()


def db(request: Request):
    return request.app.state.db


@router.post("/ingest/class-pdf")
async def upload_class_pdf(
    request:   Request,
    domain_id: int        = Form(...),
    file:      UploadFile = File(...),
):
    pdf_bytes = await file.read()
    result    = await ingest_class_pdf(
        domain_id = domain_id,
        pdf_bytes = pdf_bytes,
        db        = db(request),
        llm       = llm,
    )
    return result


@router.post("/ingest/html")
async def upload_html(
    request: Request,
    body:    "HTMLIngestRequest",
):
    from app.models.ingest import HTMLIngestRequest
    return await ingest_html(
        lesson_id = body.lesson_id,
        html      = body.html,
        db        = db(request),
        llm       = llm,
    )


@router.post("/ingest/book-pdf")
async def upload_book_pdf(
    request:   Request,
    domain_id: int        = Form(...),
    file:      UploadFile = File(...),
):
    pdf_bytes = await file.read()

    async def streamer():
        gen = await ingest_book_pdf(
            domain_id = domain_id,
            pdf_bytes = pdf_bytes,
            db        = db(request),
            llm       = llm,
        )
        async for line in gen:
            yield line

    return StreamingResponse(streamer(), media_type="text/plain")