---
sprint: 1
status: proposed
---
# ADR-0002: Wire format of reading an item by id

## Context

Clients will depend on the path, statuses and bodies of the read route, so the format is a one-way door.
FastAPI's default `int` path parsing accepts `1.0`, `+1`, `" 1"` and `1_0`. Decides AC-2.1, AC-2.2, AC-2.3, AC-2.5.

## Decision

- `GET /cart/items/{item_id}`: 200 with the same body the add returned (ADR-0001's four fields).
- An integer id not in the cart: 404 with `{"detail": "Item not found"}`.
- `item_id` not an integer, meaning not ASCII digits with an optional leading "-": 422 with FastAPI's default body (proposed at chart).
- The path parameter is text checked against `^-?[0-9]+$`; the app converts it itself (proposed at chart).
- Zero, negative and arbitrarily long digit strings are integers not in the cart (404); leading zeros are ignored (proposed at chart).
- Contract: `docs/contracts/cart-item-by-id.yaml`.

## Consequences

OpenAPI shows `item_id` as a string with a pattern, not an integer. The 422 error type is `string_pattern_mismatch`, not `int_parsing`.
Accepting more or fewer spellings later changes what clients observe.
