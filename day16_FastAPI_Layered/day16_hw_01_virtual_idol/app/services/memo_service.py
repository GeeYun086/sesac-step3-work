from sqlite3 import Connection

from app.db import memo_store
from app.services import idol_service


def list_memos(db: Connection, user_number: int, idol_number: int) -> list[dict]:
    idol_service.get_idol(db, idol_number)
    return memo_store.list_memos(db, user_number, idol_number)


def delete_memo(db: Connection, user_number: int, memo_number: int) -> bool:
    with db:
        return memo_store.delete_memo(db, user_number, memo_number)
