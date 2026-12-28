from sqlite3 import Connection

from app.db import schedule_store
from app.services import idol_service


def list_schedules(db: Connection, idol_number: int | None, month: str | None) -> list[dict]:
    # 아이돌이 없으면 예외, 아이돌은 있지만 일정이 없으면 빈 목록입니다.
    if idol_number is not None:
        idol_service.get_idol(db, idol_number)
    return schedule_store.list_schedules(db, idol_number, month)
