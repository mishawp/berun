from fastapi import APIRouter

from berun.auth import User, require_admin
from berun.db.connection import DB, Row
from berun.errors import fail, read_row
from berun.schemas.support import TicketInput, TicketReply
from .listings import visible_listing

router = APIRouter()


@router.get("/tickets")
def tickets(user: User, db: DB, all_users: bool = False) -> list[dict]:
    sql = """SELECT t.id,t.user_id,t.subject,t.listing_id,t.status,
                    trunc(extract(epoch FROM t.created))::bigint AS created,u.name, (SELECT body FROM ticket_messages WHERE ticket_id=t.id ORDER BY id DESC LIMIT 1)
             AS last_body FROM tickets t JOIN users u ON t.user_id=u.id"""
    if all_users:
        require_admin(user)
        return [dict(row) for row in db.execute(sql + " ORDER BY t.id DESC LIMIT 200")]
    return [dict(row) for row in db.execute(sql + " WHERE t.user_id=%s ORDER BY t.id DESC LIMIT 200", (user["id"],))]


@router.post("/tickets", status_code=201)
def create_ticket(data: TicketInput, user: User, db: DB) -> dict:
    if data.listing_id is not None:
        visible_listing(db, data.listing_id, user)
    with db.transaction():
        ticket_id = db.execute(
            "INSERT INTO tickets(user_id,subject,listing_id) VALUES (%s,%s,%s) RETURNING id",
            (user["id"], data.subject, data.listing_id),
        ).fetchone()["id"]
        db.execute("INSERT INTO ticket_messages(ticket_id,author_id,body) VALUES (%s,%s,%s)",
                   (ticket_id, user["id"], data.body))
    return {"id": ticket_id}


def ticket_access(ticket_id: int, user: User, db: DB, *, lock: bool = False) -> Row:
    return read_row(
        db, """SELECT id,user_id,subject,listing_id,status,trunc(extract(epoch FROM created))::bigint AS created
               FROM tickets WHERE id=%s AND (user_id=%s OR %s='admin')""" + (" FOR SHARE" if lock else ""),
        (ticket_id, user["id"], user["role"]), "Обращение не найдено.",
    )


@router.get("/tickets/{ticket_id}")
def ticket(ticket_id: int, user: User, db: DB) -> dict:
    row = ticket_access(ticket_id, user, db)
    messages = db.execute(
        """SELECT m.id,m.ticket_id,m.author_id,m.body,
                  trunc(extract(epoch FROM m.created))::bigint AS created,u.name,u.role FROM ticket_messages m JOIN users u ON u.id=m.author_id
           WHERE m.ticket_id=%s ORDER BY m.id""", (ticket_id,),
    )
    return {"ticket": dict(row), "messages": [dict(message) for message in messages]}


@router.post("/tickets/{ticket_id}/messages", status_code=201)
def ticket_reply(ticket_id: int, data: TicketReply, user: User, db: DB) -> dict:
    with db.transaction():
        row = ticket_access(ticket_id, user, db, lock=True)
        if row["status"] != "open":
            fail(409, "Обращение уже закрыто.")
        message_id = db.execute(
            """INSERT INTO ticket_messages(ticket_id,author_id,body) VALUES (%s,%s,%s)
               RETURNING id""", (ticket_id, user["id"], data.body),
        ).fetchone()["id"]
    return {"id": message_id}
