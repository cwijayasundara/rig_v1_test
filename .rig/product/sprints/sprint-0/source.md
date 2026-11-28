---
product: simple-cart-api
sprint: 0
engineers: 1
owner: product owner
---
# PRD: Simple Shopping Cart API, sprint 0

## Context and problem

A client (curl, a script or a future front end) needs a small HTTP API that holds one shopping cart: add an item.
This is a greenfield service: no code exists yet.

## Goals and success metrics

- Every criterion below passes under `pytest`.
- The scenario works by hand with `curl` against a running server.

## Non-goals

- No reading items back (get by id is sprint 1).
- No listing of all items.
- No update or delete of items.
- No users, authentication or multiple carts.
- No product catalogue, stock checks, totals, checkout or payment.
- No database or file persistence.

## Users and scenarios

One persona: a developer calling the API.

- S1. Adds "Coffee beans", quantity 2, price_cents 850. The response is 201 with the item and id 1.

## Functional requirements

### FR-1: Add an item to the cart

Need: put a new item in the cart.
Priority: must

- AC-1.1: WHEN POST /cart/items receives a valid name, quantity and price_cents THE SYSTEM SHALL respond 201 with the stored item, including its new id
- AC-1.2: WHEN two items with identical name, quantity and price_cents are added THE SYSTEM SHALL store two separate items with different ids
- AC-1.3: WHEN name is missing, not a string, empty or only whitespace THE SYSTEM SHALL respond 422 and store nothing
- AC-1.4: WHEN quantity is missing, not a JSON integer, or below 1 THE SYSTEM SHALL respond 422 and store nothing
- AC-1.5: WHEN price_cents is missing, not a JSON integer, or below 0 THE SYSTEM SHALL respond 422 and store nothing
- AC-1.6: WHEN name has leading or trailing whitespace THE SYSTEM SHALL respond 201 with the name trimmed
- AC-1.7: WHEN a valid request also contains `id` or any other unknown field THE SYSTEM SHALL ignore it and respond 201 with the four item fields and a server-assigned id
- AC-1.8: WHEN a valid item is added after rejected requests to an empty cart THE SYSTEM SHALL give it id 1 (this is how "store nothing" is checked)

## Data rules

- DR-1: An item has exactly four fields: `id` (integer), `name` (string), `quantity` (integer) and `price_cents` (integer).
- DR-2: `id` is assigned by the server, starts at 1, increases by 1 for each stored item and is never taken from the request.
- DR-3: `name` is stored with leading and trailing whitespace removed.
- DR-4: `quantity` is at least 1 and `price_cents` is at least 0.

## Non-functional requirements

| ID | Category | Requirement | Target | Verified by |
|---|---|---|---|---|
| NFR-1 | quality | the automated tests pass | 0 failing tests | unit |

## Examples

Add an item (AC-1.1):

```
POST /cart/items
{"name": "Coffee beans", "quantity": 2, "price_cents": 850}

201 Created
{"id": 1, "name": "Coffee beans", "quantity": 2, "price_cents": 850}
```

Validation errors (422) use FastAPI's default response body.

## Boundaries

- Always: run the tests before every commit.
- Ask first: adding a runtime dependency beyond FastAPI and uvicorn.
- Never: use floats for money.

## Integrations and constraints

- Python 3.12, FastAPI, uvicorn; pytest and FastAPI's TestClient (needs httpx) for tests.
- The cart is held in memory and is empty at every start.
- Runs locally with uvicorn; no deployment, external services or environment variables.
- Each test starts with an empty cart and ids starting at 1, so tests do not depend on run order.

## Decisions

- 2026-11-28: money is an integer number of cents, to avoid float rounding.
- 2026-11-28: adding the same name twice makes two items; merging lines is not wanted in this sprint.
- 2026-11-28: unknown request fields are ignored, not rejected.

## Open questions

none
