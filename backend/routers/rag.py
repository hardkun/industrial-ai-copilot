from fastapi import APIRouter, HTTPException

from schemas.rag import RagAskRequest, RagAskResponse
from services.chat_service import ChatServiceError
from services.embedding_service import EmbeddingServiceError
from services.rag_service import generate_rag_answer, retrieve_chunks


router = APIRouter(prefix="/rag", tags=["rag"])


@router.post("/ask", response_model=RagAskResponse)
def ask_rag(request: RagAskRequest):
    question = request.question.strip()

    if not question:
        raise HTTPException(status_code=400, detail="question cannot be empty")

    if request.top_k < 1 or request.top_k > 10:
        raise HTTPException(status_code=400, detail="top_k must be between 1 and 10")

    try:
        chunks = retrieve_chunks(question, request.top_k)

        if not chunks:
            return {
                "answer": "当前知识库暂无资料",
                "sources": [],
            }

        answer = generate_rag_answer(question, chunks)

        return {
            "answer": answer,
            "sources": chunks,
        }
    except EmbeddingServiceError:
        raise HTTPException(status_code=503, detail="Failed to generate embeddings")
    except ChatServiceError:
        raise HTTPException(status_code=503, detail="Failed to generate answer")
