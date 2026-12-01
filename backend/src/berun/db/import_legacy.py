"""One-time import from the pre-PostgreSQL version of Berun."""

import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from psycopg import sql

from .connection import Connection
from .migrate import LOCK

TABLES = (
    "users", "photos", "listings", "favorites", "chats",
    "messages", "tickets", "ticket_messages", "settings",
)
IDENTITIES = {"users", "listings", "chats", "messages", "tickets", "ticket_messages"}
TIMESTAMPS = {"created", "read_at"}


def import_legacy(db: Connection, path: Path) -> dict[str, int]:
    if not path.is_file():
        raise ValueError(f"Файл не найден: {path}")
    # The legacy process must be stopped. Immutable mode can read a WAL database on a read-only mount.
    uri = path.resolve().as_uri() + "?mode=ro&immutable=1"
    with closing(sqlite3.connect(uri, uri=True)) as source, db.transaction():
        source.row_factory = sqlite3.Row
        source.execute("BEGIN")
        db.execute("SELECT pg_advisory_xact_lock(%s)", (LOCK,))
        db.execute("LOCK TABLE users, settings IN SHARE ROW EXCLUSIVE MODE")
        if db.execute("SELECT EXISTS (SELECT 1 FROM users) AS occupied").fetchone()["occupied"]:
            raise ValueError("Для переноса нужна база PostgreSQL без пользователей и демонстрационных записей.")

        counts = {}
        with db.cursor() as cursor:
            for table in TABLES:
                rows = source.execute(f"SELECT * FROM {table}")
                columns = [column[0] for column in rows.description]
                if table == "listings":
                    columns.remove("image")
                    columns.extend(("demo_image", "photo_id"))
                statement = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(
                    sql.Identifier(table), sql.SQL(", ").join(map(sql.Identifier, columns)),
                    sql.SQL(", ").join(sql.Placeholder() for _ in columns),
                )
                counts[table] = 0
                while batch := rows.fetchmany(200):
                    cursor.executemany(statement, [_convert(table, columns, dict(row)) for row in batch])
                    counts[table] += len(batch)
                if table in IDENTITIES:
                    next_id = db.execute(
                        sql.SQL("SELECT coalesce(max(id), 0) + 1 AS id FROM {}").format(sql.Identifier(table))
                    ).fetchone()["id"]
                    db.execute(
                        sql.SQL("ALTER TABLE {} ALTER COLUMN id RESTART WITH {}").format(
                            sql.Identifier(table), sql.Literal(next_id),
                        )
                    )
        return counts


def _convert(table: str, columns: list[str], row: dict) -> tuple:
    if table == "listings":
        image = row.pop("image") or ""
        row["demo_image"] = image if image.startswith("/assets/") else None
        row["photo_id"] = image.removeprefix("/api/photos/") if image.startswith("/api/photos/") else None
    for field in TIMESTAMPS & row.keys():
        if row[field] is not None:
            row[field] = datetime.fromtimestamp(row[field], UTC)
    return tuple(row[column] for column in columns)
