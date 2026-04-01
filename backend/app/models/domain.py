from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DomainCreate(BaseModel):
    name: str
    description: Optional[str] = None
    sort_order: int = 0


class DomainUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    sort_order: Optional[int] = None


class DomainResponse(BaseModel):
    id:           int
    name:         str
    description:  Optional[str]
    sort_order:   int
    lesson_count: int = 0
    created_at:   datetime