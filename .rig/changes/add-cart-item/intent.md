---
slug: add-cart-item
type: feature
source: .rig/product/sprints/sprint-0/intents/add-cart-item.md
---
# Add an item to the cart

## Intent
A developer calling the API needs to put an item into the one cart; the service has no route for it yet.
Done: `POST /cart/items` stores a valid item in memory and answers 201 with it and its server-assigned id,
invalid input answers 422 and stores nothing, every behaviour in spec.md passes under `pytest`,
and the S1 scenario works with `curl` against `make run`.

## Open questions
none
