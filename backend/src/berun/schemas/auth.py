from typing import Annotated, Literal

from pydantic import BaseModel, StringConstraints

from .common import Input, ShortText


class Login(Input):
    email: Annotated[str, StringConstraints(max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")]
    password: Annotated[str, StringConstraints(min_length=8, max_length=128, strip_whitespace=False)]


class Registration(Login):
    name: ShortText


class Profile(Input):
    name: ShortText


class PublicAccount(BaseModel):
    id: int
    name: str


class SessionAccount(PublicAccount):
    email: str
    role: Literal["user", "admin"]
