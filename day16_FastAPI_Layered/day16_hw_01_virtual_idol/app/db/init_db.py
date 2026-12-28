import json
from contextlib import closing

from app.core.config import DATA_DIR
from app.db.connection import open_connection


def init_db() -> None:
    """테이블과 초기 데이터를 한 번에 저장하고 실패하면 모두 되돌립니다."""
    with closing(open_connection()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        # 최초 적재가 끝난 DB는 매니저가 일정을 변경해도 다시 채우지 않습니다.
        if db.execute("PRAGMA user_version").fetchone()[0] >= 1:
            return

        db.execute("""
            CREATE TABLE idols (
                idol_number INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                image TEXT NOT NULL,
                age INTEGER NOT NULL,
                personality TEXT NOT NULL,
                speaking_style TEXT NOT NULL,
                world TEXT NOT NULL,
                look TEXT NOT NULL,
                likes TEXT NOT NULL,
                catchphrase TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE schedules (
                schedule_number INTEGER PRIMARY KEY,
                idol_number INTEGER NOT NULL REFERENCES idols(idol_number),
                title TEXT NOT NULL,
                kind TEXT NOT NULL,
                starts_at TEXT NOT NULL,
                UNIQUE (idol_number, starts_at)
            )
        """)

        idols = json.loads((DATA_DIR / "idols.json").read_text(encoding="utf-8"))
        schedules = json.loads((DATA_DIR / "schedules.json").read_text(encoding="utf-8"))
        for idol in idols:
            idol["likes"] = json.dumps(idol["likes"], ensure_ascii=False)

        db.executemany("""
            INSERT INTO idols (idol_number, name, image, age, personality, speaking_style,
                               world, look, likes, catchphrase)
            VALUES (:idol_number, :name, :image, :age, :personality, :speaking_style,
                    :world, :look, :likes, :catchphrase)
        """, idols)
        db.executemany("""
            INSERT INTO schedules (schedule_number, idol_number, title, kind, starts_at)
            VALUES (:schedule_number, :idol_number, :title, :kind, :starts_at)
        """, schedules)
        db.execute("PRAGMA user_version = 1")
