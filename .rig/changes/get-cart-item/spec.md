# Spec: Get an item by id

## Behaviours
- B1 (FR-2, AC-2.1): after an item was added, `GET /cart/items/{item_id}` with its id answers 200 with the same body the add returned.
- B2 (FR-2, AC-2.4): after two different items were added, reading each by its id answers that item and not the other.
- B3 (FR-2, AC-2.1): a read changes nothing: reading the same id again answers the same body, and the next add gets the next id (proposed at chart).
- B4 (NFR-2): the existing sprint 0 tests still pass, unchanged, with 0 failing sprint 0 tests, so the add endpoint behaves as before [sensor: unit].
- B5 (FR-2, AC-2.1): reads that arrive while items are being added answer either 404 or 200 with the complete item of that id, never a partial or different item; once an add has answered 201, reading its id answers 200 (proposed at chart).
- B6 (FR-2, AC-2.2): an integer id that is not in the cart, including any id on an empty cart, answers 404 with `{"detail": "Item not found"}`.
- B7 (FR-2, AC-2.2): `0`, `-0` and negative ids such as `-1` answer 404 with `{"detail": "Item not found"}`, also when the cart holds items (proposed at chart).
- B8 (FR-2, AC-2.2): a very long digit string (5000 digits, with or without a leading "-") answers 404 with `{"detail": "Item not found"}`, never 422 or 500 (proposed at chart).
- B9 (FR-2, AC-2.1): leading zeros do not change the integer: `001` reads item 1 (proposed at chart).
- B10 (FR-2, AC-2.3): an item_id that is not an integer, such as `abc` or `1.5`, answers 422 with FastAPI's default body, a `detail` array.
- B11 (FR-2, AC-2.5): an item_id not written as ASCII digits with an optional leading "-" is treated as not an integer and answers 422, never 200: `1.0`, `+1`, `1_0`, `" 1"`, `"1 "`, `"1\n"`, `-`, `--1` and non-ASCII digits such as `١` (proposed at chart).
- B12 (NFR-2): unchanged: `GET /openapi.json` answers 200 with `info.title` "Simple Shopping Cart API", as `tests/test_smoke.py` asserts [sensor: unit]

`item_id` is the path segment after percent-decoding.

## Decisions
- The B10 and B11 tests also assert `detail[0].type == "string_pattern_mismatch"` and `loc == ["path", "item_id"]`, as ADR-0002 fixes (proposed at start).
- `CartStore.get` takes no lock, unlike the intent's Design row: the list only grows and items are frozen, so no test could prove one. The B5 tests are regression checks (proposed at start).
- S1 and S2 are run with `curl` against `make run` during the build (proposed at start).

## Blast radius
- src/cart/main.py
- src/cart/store.py
- tests/test_get_cart_item.py

## Out of scope
- Listing, updating or deleting items, and totals.
- Any change to the add endpoint's behaviour or an existing response shape.
- Editing the sprint 0 tests, tests/conftest.py or docs/contracts/cart-items.yaml.
- Custom handling for paths the route does not match, or for other methods.
- Users, authentication, persistence, environment variables or runtime dependencies.

## Open questions
none
