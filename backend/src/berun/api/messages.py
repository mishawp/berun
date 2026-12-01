from fastapi import APIRouter

from berun.auth import User
from berun.db.connection import DB, Row
from berun.errors import fail, read_row
from berun.schemas.messages import MessageInput, OfferInput
from .listings import visible_listing

router = APIRouter()


def unread_count(db: DB, user_id: int) -> int:
    return db.execute(
        """SELECT count(*) AS count FROM messages m JOIN chats c ON c.id=m.chat_id
           JOIN listings l ON l.id=c.listing_id
           WHERE (l.owner_id=%s OR c.seller_id=%s) AND m.sender_id<>%s AND m.read_at IS NULL""",
        (user_id, user_id, user_id),
    ).fetchone()["count"]


CHAT_FIELDS = """SELECT c.id,c.listing_id,c.seller_id,l.owner_id,l.title,l.status,COALESCE('/api/photos/' || l.photo_id, l.demo_image) AS image,
                        buyer.name AS buyer,seller.name AS seller
                 FROM chats c JOIN listings l ON l.id=c.listing_id
                 JOIN users buyer ON buyer.id=l.owner_id JOIN users seller ON seller.id=c.seller_id"""


@router.post("/listings/{listing_id}/offers", status_code=201)
def offer(listing_id: int, data: OfferInput, user: User, db: DB) -> dict:
    with db.transaction():
        row = visible_listing(db, listing_id, user, lock=True)
        if row["owner_id"] == user["id"] or row["status"] != "active":
            fail(409, "Эта заявка недоступна для предложений.")
        chat = db.execute(
            "INSERT INTO chats(listing_id,seller_id) VALUES (%s,%s) ON CONFLICT DO NOTHING RETURNING id",
            (listing_id, user["id"]),
        ).fetchone()
        if chat is None:
            chat = db.execute(
                "SELECT id FROM chats WHERE listing_id=%s AND seller_id=%s", (listing_id, user["id"]),
            ).fetchone()
        chat_id = chat["id"]
        db.execute(
            "INSERT INTO messages(chat_id,sender_id,body,price) VALUES (%s,%s,%s,%s)",
            (chat_id, user["id"], data.body, data.price),
        )
    return {"id": chat_id}


@router.get("/chats")
def chats(user: User, db: DB) -> list[dict]:
    rows = db.execute(
        """SELECT thread.*,m.body AS last_body,trunc(extract(epoch FROM m.created))::bigint AS last_time,
                  (SELECT count(*) FROM messages unread WHERE unread.chat_id=thread.id
                   AND unread.sender_id<>%s AND unread.read_at IS NULL) AS unread
           FROM (""" + CHAT_FIELDS + """) thread JOIN messages m ON m.id=(
               SELECT id FROM messages WHERE chat_id=thread.id ORDER BY id DESC LIMIT 1)
           WHERE thread.owner_id=%s OR thread.seller_id=%s ORDER BY m.id DESC""",
        (user["id"], user["id"], user["id"]),
    )
    return [dict(row) for row in rows]


def chat_access(chat_id: int, user: User, db: DB, *, lock: bool = False) -> Row:
    return read_row(
        db, CHAT_FIELDS + " WHERE c.id=%s AND (l.owner_id=%s OR c.seller_id=%s)" + (" FOR SHARE OF l" if lock else ""),
        (chat_id, user["id"], user["id"]), "Диалог не найден.",
    )


@router.get("/chats/{chat_id}")
def chat(chat_id: int, user: User, db: DB) -> dict:
    thread = chat_access(chat_id, user, db)
    rows = db.execute(
        """SELECT id,chat_id,sender_id,body,price,trunc(extract(epoch FROM created))::bigint AS created,
                  trunc(extract(epoch FROM read_at))::bigint AS read_at
           FROM (SELECT * FROM messages WHERE chat_id=%s ORDER BY id DESC LIMIT 200) recent
           ORDER BY id""", (chat_id,),
    )
    return {"thread": dict(thread), "messages": [dict(row) for row in rows]}


@router.post("/chats/{chat_id}/read")
def read_chat(chat_id: int, user: User, db: DB) -> dict:
    chat_access(chat_id, user, db)
    with db.transaction():
        db.execute(
            "UPDATE messages SET read_at=now() WHERE chat_id=%s AND sender_id<>%s AND read_at IS NULL",
            (chat_id, user["id"]),
        )
    return {"unread": unread_count(db, user["id"])}


@router.post("/chats/{chat_id}/messages", status_code=201)
def send_message(chat_id: int, data: MessageInput, user: User, db: DB) -> dict:
    with db.transaction():
        thread = chat_access(chat_id, user, db, lock=True)
        if thread["status"] == "hidden":
            fail(409, "Переписка закрыта модератором.")
        message_id = db.execute(
            """INSERT INTO messages(chat_id,sender_id,body,price) VALUES (%s,%s,%s,%s)
               RETURNING id""", (chat_id, user["id"], data.body, data.price),
        ).fetchone()["id"]
    return {"id": message_id}
