import os
from contextlib import ExitStack
from uuid import uuid4

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg import sql
from psycopg.conninfo import make_conninfo

from berun.main import app


@pytest.fixture
def database_url(monkeypatch):
    base = os.environ.get("BERUN_TEST_DATABASE_URL")
    if not base:
        pytest.skip("Set BERUN_TEST_DATABASE_URL or run the Docker Compose test service.")
    schema = "test_" + uuid4().hex
    with psycopg.connect(base, autocommit=True) as control:
        control.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
        url = make_conninfo(base, options=f"-csearch_path={schema}")
        monkeypatch.setenv("DATABASE_URL", url)
        monkeypatch.setenv("BERUN_DEMO", "0")
        try:
            yield url
        finally:
            control.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))


@pytest.fixture
def clients(database_url):
    with ExitStack() as stack:
        stack.enter_context(TestClient(app))
        yield lambda: stack.enter_context(_client())


def _client():
    # The fixture runs the application lifespan once. Each independent client gets its own cookies.
    from contextlib import closing
    return closing(TestClient(app))
