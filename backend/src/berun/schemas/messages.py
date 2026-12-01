
from .common import BodyText, Input, Money


class MessageInput(Input):
    body: BodyText
    price: Money | None = None


class OfferInput(MessageInput):
    price: Money
