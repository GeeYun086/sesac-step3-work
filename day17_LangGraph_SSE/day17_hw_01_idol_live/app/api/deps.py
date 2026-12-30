from collections.abc import Iterator
from sqlite3 import Connection, Row
from typing import Annotated

from fastapi import Depends, HTTPException, Path
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.db.connection import open_connection
from app.services import auth_service, idol_service


def get_connection() -> Iterator[Connection]:
    db = open_connection()
    try:
        yield db
    finally:
        db.close()


ConnectionDep = Annotated[Connection, Depends(get_connection)]


def get_current_user(
    db: ConnectionDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(HTTPBearer(auto_error=False))],
) -> Row:
    user = auth_service.current_user(db, credentials.credentials) if credentials else None
    if user is None:
        raise HTTPException(401, "로그인이 필요합니다.", headers={"WWW-Authenticate": "Bearer"})
    return user


UserDep = Annotated[Row, Depends(get_current_user)]


def require_fan(user: UserDep) -> Row:
    if user["role"] != "fan":
        raise HTTPException(403, "팬만 사용할 수 있습니다.")
    return user


def require_manager(user: UserDep) -> None:
    if user["role"] != "manager":
        raise HTTPException(403, "매니저만 사용할 수 있습니다.")


FanDep = Annotated[Row, Depends(require_fan)]


IdolNumber = Annotated[int, Path(gt=0)]


def get_chat_idol(idol_number: IdolNumber, db: ConnectionDep) -> dict:
    return idol_service.get_idol(db, idol_number)


ChatIdolDep = Annotated[dict, Depends(get_chat_idol)]
