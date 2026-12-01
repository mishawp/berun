import os
from collections.abc import Iterator
from typing import Annotated, Any

import psycopg
from fastapi import Depends, Request
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

Row = dict[str, Any]
Connection = psycopg.Connection[Row]


def connect(**kwargs) -> Connection:
    return psycopg.connect(os.environ.get("DATABASE_URL", ""), row_factory=dict_row, **kwargs)


def create_pool() -> ConnectionPool[Connection]:
    return ConnectionPool(
        os.environ.get("DATABASE_URL", ""),
        kwargs={"row_factory": dict_row, "autocommit": True},
        min_size=1,
        max_size=int(os.environ.get("BERUN_DB_POOL_SIZE", "8")),
        timeout=5,
        open=False,
        check=ConnectionPool.check_connection,
    )


def database(request: Request) -> Iterator[Connection]:
    with request.app.state.pool.connection() as db:
        yield db


DB = Annotated[Connection, Depends(database, scope="function")]
