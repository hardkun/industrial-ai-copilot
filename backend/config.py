import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


DEFAULT_CORS_ORIGINS = [
    "http://127.0.0.1:5500",
    "http://localhost:5500",
    "http://127.0.0.1:5501",
    "http://localhost:5501",
]


def parse_cors_origins(value: str | None) -> list[str]:
    if not value:
        return DEFAULT_CORS_ORIGINS

    return [origin.strip() for origin in value.split(",") if origin.strip()]


@dataclass
class Settings:
    embedding_api_key: str = os.getenv("EMBEDDING_API_KEY", "")
    embedding_base_url: str = os.getenv(
        "EMBEDDING_BASE_URL",
        "https://api.siliconflow.cn/v1",
    )
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3")
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    llm_base_url: str = os.getenv("LLM_BASE_URL", "https://api.siliconflow.cn/v1")
    llm_model: str = os.getenv("LLM_MODEL", "")
    database_path: str = os.getenv("DATABASE_PATH", "app.db")
    cors_origins: list[str] = None

    def __post_init__(self):
        self.cors_origins = parse_cors_origins(os.getenv("CORS_ORIGINS"))


settings = Settings()
