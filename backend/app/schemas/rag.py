
from pydantic import BaseModel


class RAGChatRequest(BaseModel):
    question: str
    project_id: int


class RAGChatResponse(BaseModel):
    question: str
    answer: str
    sources: list[dict]
