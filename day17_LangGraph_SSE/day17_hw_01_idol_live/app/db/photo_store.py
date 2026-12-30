from datetime import datetime, timedelta
from sqlite3 import Connection

from app.core.config import PHOTO_TIMEOUT


def reserve(db: Connection, user: int, idol: int, now: datetime) -> int | None:
    """동시 요청도 하루 세 장을 넘지 않게 예약하고 생성 전에 잠금을 풉니다."""
    stale = now - timedelta(seconds=PHOTO_TIMEOUT + 60)
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            """
            UPDATE photo_requests SET status='failed'
            WHERE status='pending' AND requested_at < ?
        """,
            (stale.isoformat(timespec="seconds"),),
        )
        count = db.execute(
            """
            SELECT count(*) FROM photo_requests WHERE user_number=?
            AND substr(requested_at,1,10)=? AND status IN ('pending','success')
        """,
            (user, now.date().isoformat()),
        ).fetchone()[0]
        if count >= 3:
            return None
        return db.execute(
            """
            INSERT INTO photo_requests(user_number,idol_number,requested_at,status)
            VALUES (?,?,?,'pending')
        """,
            (user, idol, now.isoformat(timespec="seconds")),
        ).lastrowid


def finish(db: Connection, number: int, photo: str | None) -> None:
    with db:
        db.execute(
            """
            UPDATE photo_requests SET status=?, photo_path=? WHERE photo_number=?
        """,
            ("success" if photo else "failed", photo, number),
        )
