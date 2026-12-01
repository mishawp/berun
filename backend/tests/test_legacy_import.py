import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

import pytest

from berun.auth import password_hash
from berun.db.connection import connect
from berun.db.import_legacy import import_legacy
from berun.db.migrate import migrate


def test_import_preserves_ids_and_relationships(database_url, tmp_path):
    source = tmp_path / "legacy.sqlite3"
    schema = Path(__file__).with_name("fixtures").joinpath("legacy.sql").read_text()
    timestamp = 1730000000
    with closing(sqlite3.connect(source)) as legacy, legacy:
        legacy.execute("PRAGMA journal_mode = WAL")
        legacy.executescript(schema)
        legacy.execute("INSERT INTO users VALUES (21, 'buyer@example.org', 'Покупатель', ?, 'user', ?)",
                       (password_hash("test-password"), timestamp))
        legacy.execute("INSERT INTO users VALUES (29, 'seller@example.org', 'Продавец', NULL, 'user', ?)", (timestamp,))
        legacy.execute("INSERT INTO photos VALUES ('existing-photo', 21, ?)", (b'image bytes',))
        legacy.execute(
            """INSERT INTO listings VALUES (35,21,'Старая заявка','Описание заявки','electronics',25000,'Москва',
               55.75,37.62,NULL,'/api/photos/existing-photo','active',?)""", (timestamp,),
        )
        legacy.execute("INSERT INTO favorites VALUES (29, 35)")
        legacy.execute("INSERT INTO chats VALUES (40, 35, 29)")
        legacy.execute("INSERT INTO messages VALUES (47, 40, 29, 'Предложение', 20000, ?, NULL)", (timestamp,))
        legacy.execute("INSERT INTO tickets VALUES (54, 29, 'Обращение', 35, 'open', ?)", (timestamp,))
        legacy.execute("INSERT INTO ticket_messages VALUES (61, 54, 29, 'Вопрос', ?)", (timestamp,))
        legacy.execute("INSERT INTO settings VALUES ('demo-seeded')")

    initial = source.read_bytes()
    with connect(autocommit=True) as db:
        migrate(db)
        assert import_legacy(db, source) == {
            "users": 2, "photos": 1, "listings": 1, "favorites": 1, "chats": 1,
            "messages": 1, "tickets": 1, "ticket_messages": 1, "settings": 1,
        }
        listing = db.execute("SELECT owner_id, photo_id, created FROM listings WHERE id=35").fetchone()
        assert listing == {"owner_id": 21, "photo_id": "existing-photo", "created": datetime.fromtimestamp(timestamp, UTC)}
        assert db.execute("SELECT content FROM photos WHERE id='existing-photo'").fetchone()["content"] == b"image bytes"
        assert db.execute("SELECT chat_id FROM messages WHERE id=47").fetchone()["chat_id"] == 40
        assert db.execute("SELECT ticket_id FROM ticket_messages WHERE id=61").fetchone()["ticket_id"] == 54
        assert db.execute("INSERT INTO users(email,name) VALUES ('new@example.org','Новый') RETURNING id").fetchone()["id"] == 30
        with pytest.raises(ValueError, match="без пользователей"):
            import_legacy(db, source)

    assert source.read_bytes() == initial
