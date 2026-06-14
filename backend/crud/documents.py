from db import get_connection


def row_to_dict(row):
    if row is None:
        return None

    return dict(row)


def create_document(document, created_at: str, updated_at: str):
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO documents (
                title,
                source,
                category,
                content,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                document.title.strip(),
                document.source,
                document.category,
                document.content.strip(),
                created_at,
                updated_at,
            ),
        )
        conn.commit()

        row = conn.execute(
            """
            SELECT id, title, source, category, content, created_at, updated_at
            FROM documents
            WHERE id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()

    return row_to_dict(row)


def list_documents():
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, title, source, category, content, created_at, updated_at
            FROM documents
            ORDER BY id DESC
            """
        ).fetchall()

    return [row_to_dict(row) for row in rows]


def get_document(document_id: int):
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT id, title, source, category, content, created_at, updated_at
            FROM documents
            WHERE id = ?
            """,
            (document_id,),
        ).fetchone()

    return row_to_dict(row)


def delete_document(document_id: int):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id FROM documents WHERE id = ?",
            (document_id,),
        ).fetchone()

        if row is None:
            return False

        conn.execute(
            "DELETE FROM document_chunks WHERE document_id = ?",
            (document_id,),
        )
        conn.execute(
            "DELETE FROM documents WHERE id = ?",
            (document_id,),
        )
        conn.commit()

    return True
