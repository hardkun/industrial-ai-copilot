from openai import OpenAI

from config import settings


class ChatServiceError(Exception):
    pass


def generate_answer(messages: list[dict]) -> str:
    if not settings.llm_api_key or not settings.llm_model:
        raise ChatServiceError("LLM configuration is missing")

    try:
        client = OpenAI(
            api_key=settings.llm_api_key,
            base_url=settings.llm_base_url,
        )
        response = client.chat.completions.create(
            model=settings.llm_model,
            messages=messages,
        )
        content = response.choices[0].message.content
        if not content:
            raise ChatServiceError("LLM response is empty")

        return content
    except Exception as exc:
        print(f"LLM API error: {exc}")
        raise ChatServiceError("Failed to generate answer") from exc
