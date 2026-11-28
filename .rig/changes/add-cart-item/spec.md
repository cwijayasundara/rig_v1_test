# Spec: Add an item to the cart

## Behaviours
- B1 (FR-1, AC-1.1, DR-1): `POST /cart/items` with a valid name, quantity and price_cents answers 201 with the stored item, including its new id; the body has exactly four fields, `id` (integer), `name` (string), `quantity` (integer) and `price_cents` (integer).
- B2 (FR-1, DR-2): `id` is assigned by the server, starts at 1, increases by 1 for each stored item and is never taken from the request.
- B3 (FR-1, AC-1.2): two adds with identical name, quantity and price_cents store two separate items with different ids.
- B4 (FR-1, AC-1.6, DR-3): a name with leading or trailing whitespace answers 201 and is stored and returned with that whitespace removed; inner whitespace is kept (proposed at chart).
- B5 (FR-1, AC-1.7, DR-1, DR-2): a valid request that also contains `id` or any other unknown field answers 201, ignoring it, with the four item fields and a server-assigned id.
- B6 (NFR-1): each app built by `create_app()` starts with an empty cart and first id 1, and the automated tests have 0 failing tests.
- B7 (FR-1, AC-1.3): a name that is missing, not a string, empty or only whitespace answers 422 and stores nothing.
- B8 (FR-1, AC-1.4, DR-4): a quantity that is missing, not a JSON integer, or below 1 answers 422 and stores nothing; 1 is accepted.
- B9 (FR-1, AC-1.5, DR-4): a price_cents that is missing, not a JSON integer, or below 0 answers 422 and stores nothing; 0 is accepted.
- B10 (FR-1, AC-1.8): a valid item added after rejected requests to an empty cart gets id 1.
- B11 (FR-1): a body that is absent, is UTF-8 text but not valid JSON, is not a JSON object, or has `NaN`, `Infinity` or `1e400` as quantity or price_cents, or has a name holding an unpaired surrogate escape (such as `\ud800`), answers 422 (never 500) with a `detail` array and stores nothing (proposed at chart).
- B12 (FR-1, DR-2): adds that arrive at the same moment lose no item and never get the same id; N such adds to an empty cart get exactly the ids 1 to N (proposed at chart).
- B13 (NFR-1): unchanged: `GET /openapi.json` answers 200 with `info.title` "Simple Shopping Cart API", as `tests/test_smoke.py` asserts [sensor: unit]

A "JSON integer" is a number written without a fraction or exponent: `2`, never `2.0`, `"2"` or `true` (proposed at chart).

## Blast radius
- src/cart/main.py
- src/cart/schemas.py
- src/cart/store.py
- tests/conftest.py
- tests/test_add_cart_item.py

## Out of scope
- Any route that reads, lists, updates or deletes items.
- Merging lines with the same name.
- Users, authentication, multiple carts, catalogue, stock checks, totals, checkout or payment.
- Database or file persistence, and environment variables.
- A runtime dependency beyond FastAPI and uvicorn.
- Floats for money.

## Open questions
none
