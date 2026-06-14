from openai import OpenAI

from config import settings


class EmbeddingServiceError(Exception):
    pass


def get_embedding(text: str) -> list[float]:
    if not settings.embedding_api_key:
        raise EmbeddingServiceError("Embedding API key is not configured")

    try:
        client = OpenAI(
            api_key=settings.embedding_api_key,
            base_url=settings.embedding_base_url,
        )
        response = client.embeddings.create(
            model=settings.embedding_model,
            input=text,
        )
        return response.data[0].embedding
    except Exception as exc:
        print(f"Embedding API error: {exc}")
        raise EmbeddingServiceError("Failed to generate embedding") from exc
