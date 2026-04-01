from pydantic import BaseModel
from datetime import datetime


class ChatMessage(BaseModel):
    role:       str
    content:    str
    created_at: datetime | None = None


class ChatRequest(BaseModel):
    message: str


class ChatHistoryResponse(BaseModel):
    session_id: int
    messages:   list[ChatMessage]