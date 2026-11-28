import math
from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from cart.schemas import ItemOut, NewItem
from cart.store import CartStore

# More digits than any id the cart can hold; int() refuses very long strings.
_MAX_ID_DIGITS = 18


def _to_id(text: str) -> int | None:
    """The id an integer spelled in ASCII digits can name, or None for no item."""
    digits = text.lstrip("0")
    if digits.startswith("-") or not 0 < len(digits) <= _MAX_ID_DIGITS:
        return None
    return int(digits)


def _json_safe(value: object) -> object:
    """Replace what a JSON response cannot carry: NaN, infinities, lone surrogates."""
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    if isinstance(value, str):
        return value.encode(errors="backslashreplace").decode()
    if isinstance(value, dict):
        return {_json_safe(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_json_safe(item) for item in value]
    return value


async def _validation_error_response(
    request: Request, error: RequestValidationError
) -> JSONResponse:
    """FastAPI's default 422 body, safe to serialise whatever the input was."""
    detail = _json_safe(jsonable_encoder(error.errors()))
    return JSONResponse(status_code=422, content={"detail": detail})


def create_app() -> FastAPI:
    """Build an app that owns its own, empty cart."""
    app = FastAPI(title="Simple Shopping Cart API")
    app.exception_handler(RequestValidationError)(_validation_error_response)
    cart = CartStore()

    @app.post("/cart/items", status_code=201)
    async def add_item(new: NewItem) -> ItemOut:
        item = cart.add(new.name, new.quantity, new.price_cents)
        return ItemOut.model_validate(item)

    @app.get("/cart/items/{item_id}")
    async def get_item(
        item_id: Annotated[str, Path(pattern=r"^-?[0-9]+$")],
    ) -> ItemOut:
        wanted = _to_id(item_id)
        found = None if wanted is None else cart.get(wanted)
        if found is None:
            raise HTTPException(404, "Item not found")
        return ItemOut.model_validate(found)

    return app


app = create_app()
