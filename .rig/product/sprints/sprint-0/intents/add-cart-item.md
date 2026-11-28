---
sprint: 0
prd: [FR-1, NFR-1]
depends: []
estimate_days: 1
kind: boundary
owner:
status: approved
scope: [src/cart/main.py, src/cart/schemas.py, src/cart/store.py, tests/conftest.py, tests/test_add_cart_item.py]
touches: []
---
# Add an item to the cart

## Intent

A developer calling the API needs to put an item into the one cart.
Done: `POST /cart/items` stores a valid item in memory and answers 201 with it and its server-assigned id,
invalid input answers 422 and stores nothing, every behaviour below passes under `pytest`,
and the S1 scenario works with `curl` against `make run`.

## Non-goals

- Do not add any route that reads, lists, updates or deletes items.
- Do not merge lines with the same name.
- Do not add users, authentication, multiple carts, catalogue, stock checks, totals, checkout or payment.
- Do not add database or file persistence, or environment variables.
- Do not add a runtime dependency beyond FastAPI and uvicorn without asking.
- Do not use floats for money.

## Design

| Part | Responsibility | Must not |
|---|---|---|
| `cart.main` | `create_app()` builds the app with its own `CartStore`, the route and the 422 handler; `app = create_app()` | keep a module-level store |
| `cart.schemas` | `NewItem` (request, strict types) and `ItemOut` (response) | assign ids or hold state |
| `cart.store` | `Item` and `CartStore.add()`: assigns the id and keeps the item; thread-safe, a `threading.Lock` held around id assignment and append (proposed at chart) | import FastAPI or Pydantic |

## Interfaces

Contract: docs/contracts/cart-items.yaml
Example: docs/contracts/examples/cart-items-201.json
Example: docs/contracts/examples/cart-items-422.json

## Behaviours

A "JSON integer" is a number written without a fraction or exponent: `2`, never `2.0`, `"2"` or `true` (proposed at chart).

- B1 (FR-1, AC-1.1, DR-1): `POST /cart/items` with a valid name, quantity and price_cents answers 201 with the stored item, including its new id; the body has exactly four fields, `id` (integer), `name` (string), `quantity` (integer) and `price_cents` (integer).
- B2 (FR-1, DR-2): `id` is assigned by the server, starts at 1, increases by 1 for each stored item and is never taken from the request.
- B3 (FR-1, AC-1.2): two adds with identical name, quantity and price_cents store two separate items with different ids.
- B4 (FR-1, AC-1.6, DR-3): a name with leading or trailing whitespace answers 201 and is stored and returned with that whitespace removed; inner whitespace is kept (proposed at chart).
- B5 (FR-1, AC-1.7, DR-1, DR-2): a valid request that also contains `id` or any other unknown field answers 201, ignoring it, with the four item fields and a server-assigned id.
- B6 (NFR-1): each app built by `create_app()` starts with an empty cart and first id 1, and the automated tests have 0 failing tests.

### Failure behaviour

There is no downstream dependency, so there is no timeout or retry.

- B7 (FR-1, AC-1.3): a name that is missing, not a string, empty or only whitespace answers 422 and stores nothing.
- B8 (FR-1, AC-1.4, DR-4): a quantity that is missing, not a JSON integer, or below 1 answers 422 and stores nothing; 1 is accepted.
- B9 (FR-1, AC-1.5, DR-4): a price_cents that is missing, not a JSON integer, or below 0 answers 422 and stores nothing; 0 is accepted.
- B10 (FR-1, AC-1.8): a valid item added after rejected requests to an empty cart gets id 1.
- B11 (FR-1): a body that is absent, is UTF-8 text but not valid JSON, is not a JSON object, or has `NaN`, `Infinity` or `1e400` as quantity or price_cents, or has a name holding an unpaired surrogate escape (such as `\ud800`), answers 422 (never 500) with a `detail` array and stores nothing (proposed at chart).
- B12 (FR-1, DR-2): adds that arrive at the same moment lose no item and never get the same id; N such adds to an empty cart get exactly the ids 1 to N (proposed at chart).

## Tests required

All in `tests/test_add_cart_item.py`; `tests/conftest.py` gives each test a client on a new app.

- B1, B4, B5, B7, B8, B9, B11: contract (HTTP through TestClient, status and body).
- B2, B3, B6, B10: end-to-end (several requests, ids checked).
- B12: unit (many threads on one `CartStore`) and end-to-end (concurrent requests through one TestClient).

## Open questions

none
