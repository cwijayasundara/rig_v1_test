---
sprint: 1
prd: [FR-2, NFR-2]
depends: []
estimate_days: 1
kind: boundary
owner:
status: approved
scope: [src/cart/main.py, src/cart/store.py, tests/test_get_cart_item.py]
touches: []
---
# Get an item by id

## Intent

A developer can add an item but cannot read it back. FR-2 builds on FR-1, shipped in sprint 0 as `add-cart-item`.
Done: `GET /cart/items/{item_id}` answers 200, 404 or 422 as below, every behaviour passes under `pytest`,
the sprint 0 tests still pass unchanged, and S1 and S2 work with `curl` against `make run`.

## Non-goals

- Do not list all items, update or delete items, or compute totals.
- Do not change the behaviour of the add endpoint, or any existing response shape (ask first).
- Do not edit the sprint 0 tests, `tests/conftest.py` or `docs/contracts/cart-items.yaml`.
- Do not add custom handling for paths the route does not match (an empty id, an id containing "/") or for other methods.
- Do not add users, authentication, persistence, environment variables or runtime dependencies.

## Design

| Part | Responsibility | Must not |
|---|---|---|
| `cart.main` | route `GET /cart/items/{item_id}`: takes `item_id` as text matching `^-?[0-9]+$`, maps it to an id, answers `ItemOut` or 404 (ADR-0002) | rely on FastAPI's `int` path parsing, or call `int()` on an unbounded digit string |
| `cart.store` | `CartStore.get(item_id: int) -> Item \| None`: the item with exactly that id, else None (also for ids below 1), under the existing lock (proposed at chart) | import FastAPI or Pydantic, change `add`, or index the list with an id below 1 |

## Interfaces

Contract: docs/contracts/cart-item-by-id.yaml
Example: docs/contracts/examples/cart-item-by-id-200.json
Example: docs/contracts/examples/cart-item-by-id-404.json
Example: docs/contracts/examples/cart-item-by-id-422.json

## Behaviours

`item_id` is the path segment after percent-decoding.

- B1 (FR-2, AC-2.1): after an item was added, `GET /cart/items/{item_id}` with its id answers 200 with the same body the add returned.
- B2 (FR-2, AC-2.4): after two different items were added, reading each by its id answers that item and not the other.
- B3 (FR-2, AC-2.1): a read changes nothing: reading the same id again answers the same body, and the next add gets the next id (proposed at chart).
- B4 (NFR-2): the existing sprint 0 tests still pass, unchanged, with 0 failing sprint 0 tests, so the add endpoint behaves as before.
- B5 (FR-2, AC-2.1): reads that arrive while items are being added answer either 404 or 200 with the complete item of that id, never a partial or different item; once an add has answered 201, reading its id answers 200 (proposed at chart).

### Failure behaviour

There is no downstream dependency, so there is no timeout or retry.

- B6 (FR-2, AC-2.2): an integer id that is not in the cart, including any id on an empty cart, answers 404 with `{"detail": "Item not found"}`.
- B7 (FR-2, AC-2.2): `0`, `-0` and negative ids such as `-1` answer 404 with `{"detail": "Item not found"}`, also when the cart holds items (proposed at chart).
- B8 (FR-2, AC-2.2): a very long digit string (5000 digits, with or without a leading "-") answers 404 with `{"detail": "Item not found"}`, never 422 or 500 (proposed at chart).
- B9 (FR-2, AC-2.1): leading zeros do not change the integer: `001` reads item 1 (proposed at chart).
- B10 (FR-2, AC-2.3): an item_id that is not an integer, such as `abc` or `1.5`, answers 422 with FastAPI's default body, a `detail` array.
- B11 (FR-2, AC-2.5): an item_id not written as ASCII digits with an optional leading "-" is treated as not an integer and answers 422, never 200: `1.0`, `+1`, `1_0`, `" 1"`, `"1 "`, `"1\n"`, `-`, `--1` and non-ASCII digits such as `١` (proposed at chart).

## Tests required

All in `tests/test_get_cart_item.py`, using the `client` fixture of `tests/conftest.py`.

- B1, B6, B7, B8, B9, B10, B11: contract (HTTP through TestClient, status and body; spaces, newline and non-ASCII digits percent-encoded in the URL).
- B2, B3: end-to-end (several requests).
- B4: regression (`uv run pytest -q`; `tests/test_add_cart_item.py` and `tests/test_smoke.py` unedited).
- B5: unit (threads adding and getting on one `CartStore`) and end-to-end (concurrent requests through one TestClient).

## Open questions

none
