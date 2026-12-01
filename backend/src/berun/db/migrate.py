from importlib.resources import files

from .connection import Connection

LOCK = 481507392


def migrate(db: Connection) -> None:
    directory = files("berun.db").joinpath("migrations")
    with db.transaction():
        db.execute("SELECT pg_advisory_xact_lock(%s)", (LOCK,))
        db.execute(
            """CREATE TABLE IF NOT EXISTS schema_migrations (
               version text PRIMARY KEY, applied_at timestamptz NOT NULL DEFAULT now()
            )"""
        )
        applied = {row["version"] for row in db.execute("SELECT version FROM schema_migrations")}
        for migration in sorted(directory.iterdir(), key=lambda item: item.name):
            if migration.name.endswith(".sql") and migration.name not in applied:
                db.execute(migration.read_text(encoding="utf-8"))
                db.execute("INSERT INTO schema_migrations(version) VALUES (%s)", (migration.name,))
