from pydantic import BaseModel


class RagAskRequest(BaseModel):
    question: str
    top_k: int = 5


class RagSource(BaseModel):
    source: str | None = None
    category: str | None = None
    text: str
    score: float


class RagAskResponse(BaseModel):
    answer: str
    sources: list[RagSource]
