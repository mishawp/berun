from typing import Literal

from .common import BodyText, Input, ShortText


class TicketInput(Input):
    subject: ShortText
    body: BodyText
    listing_id: int | None = None


class TicketReply(Input):
    body: BodyText


class TicketStatus(Input):
    status: Literal["open", "closed"]
