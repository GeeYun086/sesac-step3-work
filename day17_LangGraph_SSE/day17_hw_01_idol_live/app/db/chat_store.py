from sqlite3 import Connection


def history(db: Connection, user: int, idol: int, limit: int = -1) -> list[dict]:
    """전체 또는 최근 N개를 대화 순서대로 반환합니다."""
    rows = db.execute(
        """
        SELECT sender, message, photo_path, sent_at FROM messages
        WHERE user_number = ? AND idol_number = ?
        ORDER BY message_number DESC LIMIT ?
    """,
        (user, idol, limit),
    ).fetchall()
    return [dict(row) for row in reversed(rows)]


def save_turn(
    db: Connection, user: int, idol: int, question: str, reply: str, photo: str | None, sent: str, answered: str
) -> None:
    with db:
        db.executemany(
            """
            INSERT INTO messages(user_number, idol_number, sender, message, photo_path, sent_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """,
            [(user, idol, "fan", question, None, sent), (user, idol, "idol", reply, photo, answered)],
        )
