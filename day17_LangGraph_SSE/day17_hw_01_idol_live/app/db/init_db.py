import json
from contextlib import closing
from sqlite3 import Connection

from app.core.config import DATA_DIR
from app.db.connection import open_connection


def init_db() -> None:
    """테이블과 초기 데이터를 한 번에 저장하고 실패하면 모두 되돌립니다."""
    with closing(open_connection()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version < 1:
            _init_catalog(db)
        if version < 2:
            _init_accounts(db)
        if version < 3:
            _init_chat(db)
            db.execute("PRAGMA user_version = 3")


def _init_catalog(db: Connection) -> None:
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

def _init_accounts(db: Connection) -> None:
    db.execute("""
        CREATE TABLE users (
            user_number INTEGER PRIMARY KEY,
            login_id TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            nickname TEXT NOT NULL,
            role TEXT NOT NULL CHECK (role IN ('fan', 'manager'))
        )
    """)
    db.execute("""
        CREATE TABLE sessions (
            token_hash TEXT PRIMARY KEY NOT NULL,
            user_number INTEGER NOT NULL REFERENCES users(user_number) ON DELETE CASCADE,
            expires_at INTEGER NOT NULL
        )
    """)
    db.execute("""
        CREATE TABLE memos (
            memo_number INTEGER PRIMARY KEY AUTOINCREMENT,
            user_number INTEGER NOT NULL REFERENCES users(user_number) ON DELETE CASCADE,
            idol_number INTEGER NOT NULL REFERENCES idols(idol_number),
            content TEXT NOT NULL
        )
    """)


def _init_chat(db: Connection) -> None:
    db.execute("""
        CREATE TABLE messages (
            message_number INTEGER PRIMARY KEY,
            user_number INTEGER NOT NULL REFERENCES users ON DELETE CASCADE,
            idol_number INTEGER NOT NULL REFERENCES idols,
            sender TEXT NOT NULL CHECK(sender IN ('fan','idol')),
            message TEXT NOT NULL,
            photo_path TEXT,
            sent_at TEXT NOT NULL
        )
    """)
    db.execute("CREATE INDEX conversation ON messages(user_number, idol_number, message_number)")
    db.execute("""
        CREATE TABLE photo_requests (
            photo_number INTEGER PRIMARY KEY AUTOINCREMENT,
            user_number INTEGER NOT NULL REFERENCES users ON DELETE CASCADE,
            idol_number INTEGER NOT NULL REFERENCES idols,
            requested_at TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('pending','success','failed')),
            photo_path TEXT
        )
    """)
