from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field


def _trimmed_name(value: str) -> str:
    value.encode()  # an unpaired surrogate raises here, as a validation error
    name = value.strip()
    if not name:
        raise ValueError("name must not be empty or only whitespace")
    return name


Name = Annotated[str, Field(strict=True), AfterValidator(_trimmed_name)]


class NewItem(BaseModel):
    name: Name
    quantity: Annotated[int, Field(strict=True, ge=1)]
    price_cents: Annotated[int, Field(strict=True, ge=0)]


class ItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    quantity: int
    price_cents: int
