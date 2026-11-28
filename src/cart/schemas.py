from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field


def _reject_unpaired_surrogates(value: str) -> None:
    """Raise a ValueError for text that UTF-8, and so a response, cannot carry."""
    value.encode()


def _trimmed_name(value: str) -> str:
    _reject_unpaired_surrogates(value)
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
