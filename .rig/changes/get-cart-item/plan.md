# Get an item by id: implementation plan
**Goal:** `GET /cart/items/{item_id}` answers 200 with the item, 404 for an integer id not in the cart, 422 otherwise.
**Architecture:** one route in `cart.main`, one method on `cart.store.CartStore` (ADR-0002).
**Tech stack:** Python 3.12, FastAPI, pytest with TestClient, mypy strict. **Spec:** .rig/changes/get-cart-item/spec.md
**Constraints:** no new dependency; add endpoint and response shapes unchanged; sprint 0 tests and tests/conftest.py unedited; `cart.store` imports no FastAPI or Pydantic; test names carry B-numbers.

## Files
- src/cart/store.py (edit)
- src/cart/main.py (edit)
- tests/test_get_cart_item.py (new)

## Interfaces
Parts and limits: the intent's `## Design` rows (the lock excepted, see Decisions). HTTP shape: docs/contracts/cart-item-by-id.yaml.
- store: `CartStore.get(item_id: int) -> Item | None`: the item with exactly that id, else None, also for ids below 1.
- main: `GET /cart/items/{item_id}` with `item_id: Annotated[str, Path(pattern=r"^-?[0-9]+$")]`, returning `ItemOut`; 404 is `HTTPException(404, "Item not found")`. A value starting "-" is not found; otherwise strip leading zeros and convert only when short enough to be an id.

## Phases
- [x] Phase 1: read an item back (B1, B2, B3, B6)
  - Write failing tests and see them fail; add `CartStore.get` and the route; `make test lint types` green.
- [x] Phase 2: every spelling of an id (B7, B8, B9, B10, B11)
  - Write failing tests; add the path pattern and the id mapping; green.
- [x] Phase 3: reads during adds, and the real server (B5)
  - Write the concurrent tests; run S1 and S2 with `curl` against `make run`.

## Tests
All in tests/test_get_cart_item.py with the `client` fixture; data as in the sprint's testplan/cases.md.
- B1 contract: add Coffee beans, `GET /cart/items/1` is 200 with the add's body
- B2 end-to-end: two different items, each read answers its own
- B3 end-to-end: two reads answer the same body; the next add gets id 2
- B5 unit and end-to-end: concurrent adds and gets give nothing or the complete item of that id; an added id is always found (regression checks)
- B6 contract: id 999, and id 1 on an empty cart: 404 `{"detail": "Item not found"}`
- B7 contract: with two items, `0`, `-0`, `-1`, `-2`: 404
- B8 contract: 5000 nines, with and without "-": 404
- B9 contract: `001` reads item 1
- B10 contract: `abc`, `1.5`: 422, `detail[0].type` "string_pattern_mismatch", `loc` ["path", "item_id"]
- B11 contract: with items 1 to 10, `1.0`, `+1`, `1_0`, `%201`, `1%20`, `1%0A`, `-`, `--1`, `%D9%A1`: 422 with the same type and loc

## Contracts
none

## Verification
- `make test`
- `make lint`
- `make types`
- S1 and S2 with `curl` against `make run`

## Review focus
- `-1` must never reach a list index; `int()` raises above 4300 digits.
- `$` in a pattern may accept a trailing newline: the `1%0A` case settles it.

## Decisions
- One implementation commit: the commit hook runs the whole suite, and later phases' frozen tests are red until built.
- The cart-item-by-id contract and examples were added at chart and are frozen.
- No lock in `CartStore.get`, unlike the chart's task: no test could prove one (chart review, deferred).
- Added from the chart review: the 422 type and loc assertions, and the `curl` run.
- The existing smoke test and sprint 0 tests keep their expectations.

## Open questions
none
