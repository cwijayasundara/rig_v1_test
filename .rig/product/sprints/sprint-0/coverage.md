# Coverage: sprint 0

- failure covered source.md:43 "AC-1.3: WHEN name is missing, not a string, empty or only whitespace THE SYSTEM SHALL respond 422 and store nothing"
- escalation proposed — no escalation or hand-off: the caller gets the HTTP response and nothing else
- ground-truth covered source.md:72 "{"id": 1, "name": "Coffee beans", "quantity": 2, "price_cents": 850}"
- security covered source.md:24 "No users, authentication or multiple carts."
- rollout covered source.md:87 "Runs locally with uvicorn; no deployment, external services or environment variables."
- accuracy n/a — no model, agent or classifier in this product
- autonomy n/a — no model, agent or classifier in this product
- fallback n/a — no model, agent or classifier in this product
- budget n/a — no model, agent or classifier in this product
- audit n/a — no model, agent or classifier in this product
