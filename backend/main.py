from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from db import get_existing_tables, init_db
from routers.documents import router as documents_router
from routers.issues import router as issues_router
from routers.rag import router as rag_router


app = FastAPI(title="Industrial AI Copilot")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents_router)
app.include_router(rag_router)
app.include_router(issues_router)


@app.on_event("startup")
def startup_event():
    init_db()


@app.get("/health")
def health_check():
    return {"status": "ok", "app": "industrial-ai-copilot"}


@app.get("/db/status")
def db_status():
    required_tables = {"documents", "document_chunks", "issues"}
    existing_tables = set(get_existing_tables())

    return {
        "initialized": required_tables.issubset(existing_tables),
        "tables": {
            table: table in existing_tables
            for table in sorted(required_tables)
        },
    }
