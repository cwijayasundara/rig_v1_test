# Product brief

## Context and intent

A developer (curl, a script or a future front end) needs a small HTTP API that holds one shopping cart.
Sprint 0 adds an item; sprint 1 reads one back by id. Success: every PRD criterion passes under `pytest` and the scenario works by hand with `curl`.

## Non-goals

- Do not read items back in sprint 0 (get by id is sprint 1).
- Do not list all items.
- Do not update or delete items.
- Do not add users, authentication or multiple carts.
- Do not add a product catalogue, stock checks, totals, checkout or payment.
- Do not add database or file persistence.

## Architecture

See [architecture.md](architecture.md).

## Constraints

- Python 3.12, FastAPI, uvicorn; pytest and TestClient (httpx) for tests.
- The cart is held in memory and is empty at every start. Runs locally; no deployment, external services or environment variables.
- Each test starts with an empty cart and ids starting at 1.
- Money is integer cents; never use floats for money.
- Ask first before adding a runtime dependency beyond FastAPI and uvicorn. Run the tests before every commit.
- NFR-1: the automated tests pass with 0 failing tests.
- NFR-2 (sprint 1): 0 failing sprint 0 tests.
- Never change the behaviour of the add endpoint; ask before changing any existing response shape.

## Interfaces

- `POST /cart/items`: `docs/contracts/cart-items.yaml`, examples in `docs/contracts/examples/`.
- `GET /cart/items/{item_id}` (sprint 1): `docs/contracts/cart-item-by-id.yaml`, examples beside it.

## Behaviours

see the intents

### Failure behaviour

see the intents

## Tests required

see the intents
