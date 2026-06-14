from datetime import datetime

from fastapi import APIRouter, HTTPException

from crud.chunks import create_chunks_for_document
from crud.documents import (
    create_document,
    delete_document,
    get_document,
    list_documents,
)
from schemas.documents import DocumentCreate, DocumentCreateResponse, DocumentResponse
from services.chunk_service import split_text
from services.embedding_service import EmbeddingServiceError, get_embedding


router = APIRouter(prefix="/documents", tags=["documents"])


def validate_document(document: DocumentCreate):
    if not document.title.strip():
        raise HTTPException(status_code=400, detail="title cannot be empty")

    if not document.content.strip():
        raise HTTPException(status_code=400, detail="content cannot be empty")


@router.post("", response_model=DocumentCreateResponse)
def create_document_api(document: DocumentCreate):
    validate_document(document)

    now = datetime.now().isoformat()
    created_document = create_document(document, created_at=now, updated_at=now)

    try:
        chunks = []
        for chunk_text in split_text(document.content):
            chunks.append(
                {
                    "text": chunk_text,
                    "embedding": get_embedding(chunk_text),
                }
            )

        create_chunks_for_document(
            document_id=created_document["id"],
            chunks=chunks,
            source=created_document["source"],
            category=created_document["category"],
        )
    except EmbeddingServiceError:
        delete_document(created_document["id"])
        raise HTTPException(
            status_code=503,
            detail="Failed to generate embeddings",
        )

    return {
        "document": created_document,
        "chunks_count": len(chunks),
    }


@router.get("", response_model=list[DocumentResponse])
def list_documents_api():
    return list_documents()


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document_api(document_id: int):
    document = get_document(document_id)

    if document is None:
        raise HTTPException(status_code=404, detail="document not found")

    return document


@router.delete("/{document_id}")
def delete_document_api(document_id: int):
    deleted = delete_document(document_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="document not found")

    return {"deleted": True}
