---
sprint: 0
updated: 2026-11-28
---
# Sprint 0 implementation plan

**Goal:** a client can add an item to the one in-memory cart through `POST /cart/items`.

**Architecture:** `cart.main` validates with `cart.schemas` and stores through `cart.store`; see `.rig/product/architecture.md`.

**Tech stack:** Python 3.12, FastAPI, uvicorn, pytest with TestClient (httpx), ruff, mypy strict.

**Design:** none

## Global constraints

- `cart.store` imports no FastAPI or Pydantic; no module-level store.
- Integers only for money; fully type-annotated (mypy strict).
- 422 bodies keep FastAPI's default `detail` shape.
- NFR-1: 0 failing tests; each test gets a new app (empty cart, ids from 1).
- No new runtime dependency without asking.

## Review focus

- Strictness: `2.0`, `"2"` and `true` must be rejected for quantity and price_cents.
- Trim happens before the empty check, so a whitespace-only name is 422.
- A rejected request never consumes an id.
- `NaN`, `Infinity` and `1e400` must not turn the default error body into a 500.
- A name holding an unpaired surrogate escape answers 422 (never 500), also when the error body echoes it, and stores nothing (proposed at chart).
- `CartStore.add` holds its `threading.Lock` around both id assignment and append; TC-12 can pass by timing without it, so check the lock by reading the code.

## Allocation

| Lane | Intents | Days | Suits | Why |
|---|---|---|---|---|
| 1 | add-cart-item | 1 | senior | sets the public contract and handles concurrency |

## Intents

### add-cart-item

Depends on: none · Estimate: 1 · Suits: senior

Files: `src/cart/main.py`, `src/cart/schemas.py`, `src/cart/store.py`; tests: `tests/conftest.py`, `tests/test_add_cart_item.py`.

Interfaces: `create_app() -> FastAPI`; `CartStore.add(name: str, quantity: int, price_cents: int) -> Item`; `Item(id, name, quantity, price_cents)`; `NewItem`, `ItemOut`; `POST /cart/items` per `docs/contracts/cart-items.yaml`.

- [ ] B1, B6: write the `client` fixture and failing tests for the 201 body with exactly four fields and for two new apps each giving id 1; see them fail
- [ ] B1, B6: implement `Item`, `CartStore`, `NewItem`, `ItemOut`, `create_app()` and the route, with plain `str` and `int` request fields and no validation rules yet; tests pass
- [ ] B2, B3, B5: write failing tests for sequential ids, identical items, and ignored `id` and unknown fields; see them fail where behaviour is missing
- [ ] B2, B3, B5: complete the store and schemas; tests pass
- [ ] B10: before any validation code, write the test that rejected requests (name `""`, quantity 0, price_cents -1) leave the next id at 1; see it fail
- [ ] B4, B7: write failing tests for trimming and for each bad name; then add the strict, trimmed name type
- [ ] B8, B9: write failing tests for each bad and boundary quantity and price_cents (raw bodies for `2.0`); then add strict bounded integers; the B10 test now passes
- [ ] B11: write failing raw-body tests for absent, malformed, non-object and non-finite bodies and for an unpaired surrogate name; then reject such names in the name type and add the 422 handler, which keeps both kinds of `input` serialisable
- [ ] B12: write the concurrent store and request tests; add a `threading.Lock` around id assignment and append in `CartStore.add`; tests pass (the route stays `async def`)
- [ ] run `make test`, `make lint`, `make types`; try the S1 `curl` against `make run`
