import time
from sqlite3 import Connection, Row

from app.core import security
from app.core.config import TOKEN_TTL_SECONDS
from app.db import session_store, user_store


def ensure_manager(db: Connection) -> None:
    if user_store.find_user(db, "manager") is None:
        salt, digest = security.new_password("manager1234")
        with db:
            user_store.create_user(db, "manager", "매니저", "manager", salt, digest)


def signup(db: Connection, login_id: str, password: str, nickname: str) -> bool:
    salt, digest = security.new_password(password)
    with db:
        return user_store.create_user(db, login_id, nickname, "fan", salt, digest)


def login(db: Connection, login_id: str, password: str) -> str | None:
    user = user_store.find_user(db, login_id)
    # 등록되지 않은 아이디도 같은 해시 계산을 거칩니다.
    salt = user["salt"] if user else "00" * 16
    digest = user["password_hash"] if user else "00" * 32
    if not security.verify_password(password, salt, digest) or user is None:
        return None
    token = security.new_token()
    expires_at = int(time.time()) + TOKEN_TTL_SECONDS
    with db:
        session_store.save_session(db, security.token_hash(token), user["user_number"], expires_at)
    return token


def current_user(db: Connection, token: str) -> Row | None:
    return session_store.current_user(db, security.token_hash(token), int(time.time()))
