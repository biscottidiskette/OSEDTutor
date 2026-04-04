from pydantic import BaseModel
from typing import Optional


class HTMLIngestRequest(BaseModel):
    html:      str
    lesson_id: int


class BookIngestRequest(BaseModel):
    domain_id: int