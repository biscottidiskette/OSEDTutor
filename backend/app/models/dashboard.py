from pydantic import BaseModel
from typing import Optional


class LessonStat(BaseModel):
    id:     int
    title:  str
    status: str
    grade:  Optional[float]
    due_at: Optional[str]


class DomainStat(BaseModel):
    id:              int
    name:            str
    description:     Optional[str]
    total_lessons:   int
    todo:            int
    inprogress:      int
    struggling:      int
    mastered:        int
    has_activity:    bool
    struggling_lessons: list[LessonStat]


class DashboardResponse(BaseModel):
    total_domains:    int
    total_lessons:    int
    lessons_complete: int
    mastered:         int
    struggling:       int
    due_today:        int
    domains:          list[DomainStat]
    suggestions:      Optional[str] = None