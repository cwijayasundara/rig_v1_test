---
slug: get-cart-item
type: feature
source: .rig/product/sprints/sprint-1/intents/get-cart-item.md
---
# Get an item by id

## Intent
A developer can add an item to the cart but cannot read it back (FR-2, building on sprint 0).
Done: `GET /cart/items/{item_id}` answers 200, 404 or 422 as in spec.md, every behaviour passes under `pytest`,
the sprint 0 tests pass unchanged, and S1 and S2 work with `curl` against `make run`.

## Open questions
none
