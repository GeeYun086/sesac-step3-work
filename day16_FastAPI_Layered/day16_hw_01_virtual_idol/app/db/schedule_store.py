from sqlite3 import Connection


def list_schedules(db: Connection, idol_number: int | None, month: str | None) -> list[dict]:
    rows = db.execute("""
        SELECT s.schedule_number, s.idol_number, i.name AS idol_name,
               s.title, s.kind, s.starts_at
        FROM schedules AS s JOIN idols AS i ON i.idol_number = s.idol_number
        WHERE (:idol_number IS NULL OR s.idol_number = :idol_number)
          AND (:month IS NULL OR substr(s.starts_at, 1, 7) = :month)
        ORDER BY s.starts_at, s.schedule_number
    """, {"idol_number": idol_number, "month": month})
    return [dict(row) for row in rows]


def insert_schedule(db: Connection, idol_number: int, title: str, kind: str,
                    starts_at: str) -> int | None:
    result = db.execute("""
        INSERT INTO schedules (idol_number, title, kind, starts_at)
        VALUES (?, ?, ?, ?) ON CONFLICT(idol_number, starts_at) DO NOTHING
    """, (idol_number, title, kind, starts_at))
    return result.lastrowid if result.rowcount else None


def upcoming(db: Connection, idol: int, now: str, kind: str | None) -> list[dict]:
    rows = db.execute("""
        SELECT title, kind, starts_at FROM schedules
        WHERE idol_number=? AND starts_at >= ? AND (? IS NULL OR kind=?)
        ORDER BY starts_at, schedule_number
    """, (idol, now, kind, kind))
    return [dict(row) for row in rows]
