---
sprint: 0
status: accepted
---
# ADR-0001: Wire format of an added item

## Context

Clients will depend on the request and response of `POST /cart/items`, and sprint 1 reads items back by id, so the format is a one-way door.
Decides AC-1.1, AC-1.7, DR-1, DR-2, DR-4.

## Decision

- JSON over HTTP; success is 201, invalid input is 422 with FastAPI's default body.
- An item has exactly four fields: `id`, `name`, `quantity`, `price_cents`; money is integer cents.
- `id` is a server-assigned integer starting at 1, increasing by 1 per stored item, never taken from the request.
- Unknown request fields are ignored. `quantity` is at least 1, `price_cents` at least 0.
- Integers are strict: `2.0`, `"2"` and `true` are rejected (proposed at chart).
- Contract: `docs/contracts/cart-items.yaml`.

## Consequences

Ids restart at 1 on every start, because the cart is in memory, so a client cannot keep an id across restarts.
Renaming a field or changing the id type later breaks clients. A misspelled unknown field is silently ignored.
