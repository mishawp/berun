from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

from .common import Input, Money, ShortText


class ListingInput(Input):
    title: Annotated[str, StringConstraints(min_length=4, max_length=120)]
    description: Annotated[str, StringConstraints(min_length=10, max_length=3000)]
    category: ShortText
    budget: Money
    city: ShortText
    lat: Annotated[float, Field(ge=-90, le=90)] | None = None
    lon: Annotated[float, Field(ge=-180, le=180)] | None = None
    phone: Annotated[str, StringConstraints(max_length=25, pattern=r"^[+0-9() -]+$")] | None = None
    photo: Annotated[str, StringConstraints(max_length=4_600_000)] | None = None
    remove_photo: bool = False


class ListingStatus(Input):
    status: Literal["active", "closed"]


class Moderation(Input):
    status: Literal["hidden", "active", "closed"]


class ListingCard(BaseModel):
    id: int
    owner_id: int
    title: str
    description: str
    category: str
    budget: int
    city: str
    lat: float | None
    lon: float | None
    image: str | None
    status: Literal["active", "closed", "hidden"]
    created: int
    author: str
    has_phone: bool
    demo: bool


class ListingDetail(ListingCard):
    phone: str | None = None


class ListingsResponse(BaseModel):
    items: list[ListingCard]
    total: int
