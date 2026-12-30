from sqlite3 import Connection, Row


def find_user(db: Connection, login_id: str) -> Row | None:
    return db.execute("SELECT * FROM users WHERE login_id = ?", (login_id,)).fetchone()


def create_user(db: Connection, login_id: str, nickname: str, role: str,
                salt: str, password_hash: str) -> bool:
    result = db.execute("""
        INSERT INTO users (login_id, nickname, role, salt, password_hash)
        VALUES (?, ?, ?, ?, ?) ON CONFLICT(login_id) DO NOTHING
    """, (login_id, nickname, role, salt, password_hash))
    return result.rowcount == 1
