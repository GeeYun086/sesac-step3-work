from sqlite3 import Connection


def list_memos(db: Connection, user_number: int, idol_number: int) -> list[dict]:
    rows = db.execute("""
        SELECT memo_number, idol_number, content FROM memos
        WHERE user_number = ? AND idol_number = ? ORDER BY memo_number
    """, (user_number, idol_number))
    return [dict(row) for row in rows]


def delete_memo(db: Connection, user_number: int, memo_number: int) -> bool:
    result = db.execute("DELETE FROM memos WHERE memo_number = ? AND user_number = ?",
                        (memo_number, user_number))
    return result.rowcount == 1
