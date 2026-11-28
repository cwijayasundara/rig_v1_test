import math

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from cart.schemas import ItemOut, NewItem
from cart.store import CartStore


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

    return app


app = create_app()
