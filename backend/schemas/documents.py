from pydantic import BaseModel


class DocumentCreate(BaseModel):
    title: str
    source: str | None = None
    category: str | None = None
    content: str


class DocumentResponse(BaseModel):
    id: int
    title: str
    source: str | None = None
    category: str | None = None
    content: str
    created_at: str
    updated_at: str


class DocumentCreateResponse(BaseModel):
    document: DocumentResponse
    chunks_count: int
