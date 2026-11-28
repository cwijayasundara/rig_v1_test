# Coverage: sprint 1

- failure covered source.md:39 "AC-2.2: WHEN GET /cart/items/{item_id} is called with an integer id that is not in the cart THE SYSTEM SHALL respond 404 with `{"detail": "Item not found"}`"
- escalation proposed — no escalation or hand-off: the caller gets the HTTP response and nothing else
- ground-truth covered source.md:61 "{"id": 1, "name": "Coffee beans", "quantity": 2, "price_cents": 850}"
- security proposed — as in sprint 0: no users or authentication, anyone who can reach the server may read any item
- rollout covered source.md:83 "Unchanged from sprint 0."
- accuracy n/a — no model, agent or classifier in this product
- autonomy n/a — no model, agent or classifier in this product
- fallback n/a — no model, agent or classifier in this product
- budget n/a — no model, agent or classifier in this product
- audit n/a — no model, agent or classifier in this product
