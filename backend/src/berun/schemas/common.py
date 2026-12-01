from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

ShortText = Annotated[str, StringConstraints(min_length=2, max_length=100)]
BodyText = Annotated[str, StringConstraints(min_length=1, max_length=3000)]
Money = Annotated[int, Field(ge=1, le=100_000_000)]


class Input(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
