from sqlite3 import Connection

from app.db import schedule_store
from app.services import idol_service


def list_schedules(db: Connection, idol_number: int | None, month: str | None) -> list[dict]:
    # 아이돌이 없으면 예외, 아이돌은 있지만 일정이 없으면 빈 목록입니다.
    if idol_number is not None:
        idol_service.get_idol(db, idol_number)
    return schedule_store.list_schedules(db, idol_number, month)


def create_schedule(db: Connection, idol_number: int, title: str, kind: str,
                    starts_at: str) -> dict | None:
    idol = idol_service.get_idol(db, idol_number)
    with db:
        number = schedule_store.insert_schedule(db, idol_number, title, kind, starts_at)
    if number is None:
        return None
    return {
        "schedule_number": number, "idol_number": idol_number, "idol_name": idol["name"],
        "title": title, "kind": kind, "starts_at": starts_at,
    }
