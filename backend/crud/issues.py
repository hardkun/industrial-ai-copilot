from db import get_connection


ISSUE_COLUMNS = """
    id,
    title,
    description,
    category,
    status,
    ai_summary,
    ai_possible_causes,
    ai_suggestions,
    risk_notice,
    human_confirmed_result,
    created_at,
    updated_at
"""


def row_to_dict(row):
    if row is None:
        return None

    return dict(row)


def create_issue(issue, created_at: str, updated_at: str):
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO issues (
                title,
                description,
                category,
                status,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                issue.title.strip(),
                issue.description.strip(),
                issue.category,
                "open",
                created_at,
                updated_at,
            ),
        )
        conn.commit()

        row = conn.execute(
            f"""
            SELECT {ISSUE_COLUMNS}
            FROM issues
            WHERE id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()

    return row_to_dict(row)


def list_issues(status: str | None = None, category: str | None = None):
    conditions = []
    params = []

    if status:
        conditions.append("status = ?")
        params.append(status)

    if category:
        conditions.append("category = ?")
        params.append(category)

    where_clause = ""
    if conditions:
        where_clause = "WHERE " + " AND ".join(conditions)

    with get_connection() as conn:
        rows = conn.execute(
            f"""
            SELECT {ISSUE_COLUMNS}
            FROM issues
            {where_clause}
            ORDER BY id DESC
            """,
            params,
        ).fetchall()

    return [row_to_dict(row) for row in rows]


def get_issue(issue_id: int):
    with get_connection() as conn:
        row = conn.execute(
            f"""
            SELECT {ISSUE_COLUMNS}
            FROM issues
            WHERE id = ?
            """,
            (issue_id,),
        ).fetchone()

    return row_to_dict(row)


def update_issue(issue_id: int, updates: dict, updated_at: str):
    if not updates:
        return get_issue(issue_id)

    set_parts = []
    params = []

    for field, value in updates.items():
        set_parts.append(f"{field} = ?")
        params.append(value)

    set_parts.append("updated_at = ?")
    params.append(updated_at)
    params.append(issue_id)

    with get_connection() as conn:
        conn.execute(
            f"""
            UPDATE issues
            SET {", ".join(set_parts)}
            WHERE id = ?
            """,
            params,
        )
        conn.commit()

    return get_issue(issue_id)


def update_issue_analysis(issue_id: int, analysis: dict, updated_at: str):
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE issues
            SET status = ?,
                ai_summary = ?,
                ai_possible_causes = ?,
                ai_suggestions = ?,
                risk_notice = ?,
                updated_at = ?
            WHERE id = ?
            """,
            (
                analysis["status"],
                analysis["ai_summary"],
                analysis["ai_possible_causes"],
                analysis["ai_suggestions"],
                analysis["risk_notice"],
                updated_at,
                issue_id,
            ),
        )
        conn.commit()

    return get_issue(issue_id)


def confirm_issue(issue_id: int, human_confirmed_result: str, updated_at: str):
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE issues
            SET human_confirmed_result = ?,
                status = ?,
                updated_at = ?
            WHERE id = ?
            """,
            (
                human_confirmed_result,
                "archived",
                updated_at,
                issue_id,
            ),
        )
        conn.commit()

    return get_issue(issue_id)


def delete_issue(issue_id: int):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id FROM issues WHERE id = ?",
            (issue_id,),
        ).fetchone()

        if row is None:
            return False

        conn.execute(
            "DELETE FROM issues WHERE id = ?",
            (issue_id,),
        )
        conn.commit()

    return True
