---
product: simple-cart-api
sprint: 1
engineers: 1
owner: product owner
---
# PRD: Simple Shopping Cart API, sprint 1: get an item by id

<!-- Brownfield: builds on the sprint 0 code (docs/sprint0/prd.md). Sprint 0's stack, data rules and boundaries still apply. FR-1, DR-1 to DR-4 and NFR-1 are sprint 0's ids. -->

## Context and problem

The existing API can add an item, but a client cannot read it back afterwards.

## Goals and success metrics

- Every criterion below and every sprint 0 criterion passes under `pytest`.

## Non-goals

- No listing of all items.
- No update or delete of items.
- No totals.

## Users and scenarios

- S1. Adds "Coffee beans", quantity 2, price_cents 850, then reads item 1. The response is 200 with the same item.
- S2. Reads item 999, which was never added. The response is 404.

## Functional requirements

### FR-2: Get an item by id

Need: read one item from the cart.
Priority: must
Depends on: FR-1

- AC-2.1: Given an item was added, when GET /cart/items/{item_id} is called with its id, then the response is 200 with the same body the add returned
- AC-2.2: WHEN GET /cart/items/{item_id} is called with an integer id that is not in the cart THE SYSTEM SHALL respond 404 with `{"detail": "Item not found"}`
- AC-2.3: WHEN item_id is not an integer THE SYSTEM SHALL respond 422
- AC-2.4: Given two different items were added, when each is read by its id, then each response is that item and not the other
- AC-2.5: WHEN item_id is not written as ASCII digits with an optional leading "-" (for example "1.0", "+1" or "1_0") THE SYSTEM SHALL treat it as not an integer and respond 422 (proposed at chart)

## Data rules

none

## Non-functional requirements

| ID | Category | Requirement | Target | Verified by |
|---|---|---|---|---|
| NFR-2 | quality | existing sprint 0 tests still pass | 0 failing sprint 0 tests | unit |

## Examples

Read an item (AC-2.1):

```
GET /cart/items/1

200 OK
{"id": 1, "name": "Coffee beans", "quantity": 2, "price_cents": 850}
```

Item not found (AC-2.2):

```
GET /cart/items/999

404 Not Found
{"detail": "Item not found"}
```

Validation errors (422) use FastAPI's default response body.

## Boundaries

- Always: extend the existing code and tests, following their layout.
- Ask first: changing any existing response shape.
- Never: change the behaviour of the add endpoint.

## Integrations and constraints

Unchanged from sprint 0.

## Decisions

none

## Open questions

none
