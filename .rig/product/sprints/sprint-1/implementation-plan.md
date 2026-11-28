---
sprint: 1
updated: 2026-11-28
---
# Sprint 1 implementation plan

**Goal:** a client can read one cart item back by its id.

**Architecture:** one new route in `cart.main` and one new `CartStore.get` in `cart.store`; see [architecture.md](../../architecture.md).

**Tech stack:** Python 3.12, FastAPI, Pydantic; pytest with TestClient; ruff, mypy strict.

**Design:** none

## Global constraints

- Extend the existing code and tests, following their layout; no new runtime dependency.
- Never change the behaviour of the add endpoint; ask before changing any existing response shape.
- NFR-2: 0 failing sprint 0 tests; do not edit them.
- `cart.store` imports neither FastAPI nor Pydantic.

## Review focus

- Ids below 1: `-1` must not reach a list index (it would return another item).
- FastAPI's `int` parsing accepts `1.0`, `+1`, `" 1"`, `1_0`: the path parameter must be pattern-checked text.
- `int()` raises above 4300 digits: a long id must answer 404, not 500.
- The 422 still goes through the existing handler; the 404 body is exactly `{"detail": "Item not found"}`.

## Allocation

| Lane | Intents | Days | Suits | Why |
|---|---|---|---|---|
| 1 | get-cart-item | 1 | any | one route and one store method; ADR-0002 fixes the format |

## Intents

### get-cart-item

Depends on: none in this sprint (builds on sprint 0's add-cart-item, already built) · Estimate: 1 · Suits: any

Files: `src/cart/main.py`, `src/cart/store.py`; tests: `tests/test_get_cart_item.py`.

Interfaces: `CartStore.get(item_id: int) -> Item | None`; `GET /cart/items/{item_id}` with `item_id: Annotated[str, Path(pattern=r"^-?[0-9]+$")]`, returning `ItemOut`; 404 via `HTTPException(404, "Item not found")`. A value starting "-" is not found; otherwise strip leading zeros and convert only when short enough to be an id, else not found.

- [ ] B1, B2, B3: write failing tests for read-back, two items and unchanged cart in `tests/test_get_cart_item.py`; see them fail
- [ ] B1, B2, B3: implement `CartStore.get` and the route; tests pass
- [ ] B6, B7, B8, B9: write failing tests (999, empty cart, 0, -0, -1, 5000 digits, 001); implement the id mapping
- [ ] B10, B11: write failing tests for each listed spelling (percent-encoded where needed); add the path pattern
- [ ] B5: write the concurrent add/get tests; read under the store's lock
- [ ] B4: run `uv run pytest -q` (0 failing, sprint 0 tests unedited), then ruff and mypy
