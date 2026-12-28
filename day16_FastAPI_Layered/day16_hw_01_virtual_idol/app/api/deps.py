from collections.abc import Iterator
from sqlite3 import Connection
from typing import Annotated

from fastapi import Depends

from app.db.connection import open_connection


def get_connection() -> Iterator[Connection]:
    db = open_connection()
    try:
        yield db
    finally:
        db.close()


ConnectionDep = Annotated[Connection, Depends(get_connection)]
