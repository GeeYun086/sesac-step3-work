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
