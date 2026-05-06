from utils.db import get_db


def save_message(user_id, role, message):
    conn = get_db()
    try:
        conn.execute(
            """
            INSERT INTO chat_memory (user_id, role, message)
            VALUES (?, ?, ?)
            """,
            (user_id, role, message),
        )
        conn.commit()
    finally:
        conn.close()


def get_last_messages(user_id, limit=6):
    conn = get_db()
    try:
        rows = conn.execute(
            """
            SELECT role, message FROM chat_memory
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
        return list(reversed(rows))
    finally:
        conn.close()
