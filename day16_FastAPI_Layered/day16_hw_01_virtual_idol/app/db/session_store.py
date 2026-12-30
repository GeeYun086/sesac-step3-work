from sqlite3 import Connection, Row


def save_session(db: Connection, token_hash: str, user_number: int, expires_at: int) -> None:
    db.execute("INSERT INTO sessions (token_hash, user_number, expires_at) VALUES (?, ?, ?)",
               (token_hash, user_number, expires_at))


def current_user(db: Connection, token_hash: str, now: int) -> Row | None:
    return db.execute("""
        SELECT u.user_number, u.nickname, u.role
        FROM sessions AS s JOIN users AS u ON u.user_number = s.user_number
        WHERE s.token_hash = ? AND s.expires_at > ?
    """, (token_hash, now)).fetchone()
