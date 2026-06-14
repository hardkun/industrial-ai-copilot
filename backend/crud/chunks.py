import json
from datetime import datetime

from db import get_connection


def create_chunks_for_document(document_id, chunks, source, category):
    created_at = datetime.now().isoformat()

    with get_connection() as conn:
        for chunk_index, chunk in enumerate(chunks):
            conn.execute(
                """
                INSERT INTO document_chunks (
                    document_id,
                    chunk_index,
                    text,
                    embedding,
                    source,
                    category,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    document_id,
                    chunk_index,
                    chunk["text"],
                    json.dumps(chunk["embedding"]),
                    source,
                    category,
                    created_at,
                ),
            )

        conn.commit()


def delete_chunks_by_document_id(document_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM document_chunks WHERE document_id = ?",
            (document_id,),
        )
        conn.commit()


def list_chunks():
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, document_id, chunk_index, text, embedding, source, category, created_at
            FROM document_chunks
            ORDER BY id ASC
            """
        ).fetchall()

    return [dict(row) for row in rows]
