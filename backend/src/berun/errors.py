from typing import NoReturn

from fastapi import HTTPException

from berun.db.connection import Connection, Row


def fail(status: int, detail: str) -> NoReturn:
    raise HTTPException(status, detail)


def read_row(db: Connection, sql: str, params: tuple, detail: str) -> Row:
    row = db.execute(sql, params).fetchone()
    if row is None:
        fail(404, detail)
    return row
