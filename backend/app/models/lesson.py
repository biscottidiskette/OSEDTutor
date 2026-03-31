from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class LessonResponse(BaseModel):
    id: int
    domain_id: int
    title: str
    content: Optional[str]
    cached_at: Optional[datetime]
    sort_order: int
    status: str = "todo"


class LessonGenerateRequest(BaseModel):
    force_regenerate: bool = False