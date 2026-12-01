from fastapi import APIRouter

from berun.auth import Admin
from berun.db.connection import DB
from berun.errors import fail
from berun.schemas.listings import Moderation
from berun.schemas.support import TicketStatus

router = APIRouter()


@router.patch("/admin/tickets/{ticket_id}")
def moderate_ticket(ticket_id: int, data: TicketStatus, user: Admin, db: DB) -> dict:
    if not db.execute("UPDATE tickets SET status=%s WHERE id=%s", (data.status, ticket_id)).rowcount:
        fail(404, "Обращение не найдено.")
    return {"status": data.status}


@router.patch("/admin/listings/{listing_id}")
def moderate_listing(listing_id: int, data: Moderation, user: Admin, db: DB) -> dict:
    if not db.execute("UPDATE listings SET status=%s WHERE id=%s", (data.status, listing_id)).rowcount:
        fail(404, "Заявка не найдена.")
    return {"status": data.status}
