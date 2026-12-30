from sqlite3 import Connection

from app.db import idol_store


class IdolNotFound(Exception):
    """요청한 번호의 아이돌이 없습니다."""


def list_idols(db: Connection) -> list[dict]:
    return idol_store.list_idols(db)


def get_idol(db: Connection, idol_number: int) -> dict:
    idol = idol_store.find_idol(db, idol_number)
    if idol is None:
        raise IdolNotFound
    return idol
