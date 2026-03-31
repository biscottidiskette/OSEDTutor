from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class LessonResponse(BaseModel):
    id:                int
    domain_id:         int
    title:             str
    content:           Optional[str]
    cached_at:         Optional[datetime]
    assignment_type:   Optional[str]
    assignment_prompt: Optional[str]
    sort_order:        int
    status:            str = "todo"


class LessonGenerateRequest(BaseModel):
    force_regenerate: bool = False


class AssignmentSubmission(BaseModel):
    answer: str = Field(..., min_length=10)


class GradeResponse(BaseModel):
    grade:         float
    feedback:      str
    gaps:          list[str]
    status:        str
    interval_days: float
    due_at:        datetime