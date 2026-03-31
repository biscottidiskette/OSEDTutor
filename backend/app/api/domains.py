from fastapi import APIRouter, Request
from app.controllers.domain_controller import (
    list_domains, get_domain, create_domain, update_domain, delete_domain
)
from app.models.domain import DomainCreate, DomainUpdate

router = APIRouter()


def db(request: Request):
    return request.app.state.db


@router.get("/domains")
async def get_domains(request: Request):
    return await list_domains(db(request))


@router.get("/domains/{domain_id}")
async def get_one_domain(domain_id: int, request: Request):
    return await get_domain(domain_id, db(request))


@router.post("/domains", status_code=201)
async def post_domain(data: DomainCreate, request: Request):
    return await create_domain(data, db(request))


@router.patch("/domains/{domain_id}")
async def patch_domain(domain_id: int, data: DomainUpdate, request: Request):
    return await update_domain(domain_id, data, db(request))


@router.delete("/domains/{domain_id}")
async def remove_domain(domain_id: int, request: Request):
    return await delete_domain(domain_id, db(request))