---
sprint: 1
updated: 2026-11-28
design: none
---
# Architecture
## Context
A small HTTP API holding one cart in memory, called by a developer (curl, a script or a future front end). No external systems.
## Technology stack
| Concern | Choice | Version | Source |
|---|---|---|---|
| Language | Python | 3.12 | PRD |
| Framework | FastAPI (Pydantic comes with it), served by uvicorn | per uv.lock | PRD |
| Data store | in-process memory, empty at every start | - | PRD |
| Test | pytest with TestClient (httpx); ruff, mypy strict | per uv.lock | PRD |
## Architecture diagram
```mermaid
flowchart LR
  client[Client] -->|HTTP JSON| main[cart.main]
  main --> schemas[cart.schemas] & store[cart.store]
```
```text
[Client] --HTTP JSON--> [cart.main] --> [cart.schemas]
                             +-------> [cart.store]
```
## Code structure
```text
src/cart/main.py         # create_app, add route, 422 handler (sprint 0, built); get route (sprint 1, planned)
src/cart/schemas.py      # request and response models (sprint 0, built)
src/cart/store.py        # Item, CartStore.add (sprint 0, built); CartStore.get (sprint 1, planned)
tests/test_smoke.py, conftest.py (a new app per test), test_add_cart_item.py  # (sprint 0, built)
tests/test_get_cart_item.py  # get-cart-item behaviours (sprint 1, planned)
```
## Containers and modules
| Module | Responsibility | Must not |
|---|---|---|
| cart.main | composition root and HTTP mapping, including path id to item (sprint 1) | hold a module-level store |
| cart.schemas | validate input, shape output | assign ids or hold state |
| cart.store | assign ids, keep and return items, thread-safe | import FastAPI or Pydantic |
## Key flows
```mermaid
sequenceDiagram
  Client->>cart.main: GET /cart/items/{item_id} (sprint 1, not ^-?[0-9]+$ answers 422)
  cart.main->>cart.store: get(id)
  cart.store-->>cart.main: Item or None
  cart.main-->>Client: 200 ItemOut, or 404 Item not found
```
```text
1. Client --> cart.main: GET /cart/items/{item_id}  (sprint 1; not ^-?[0-9]+$: 422, stop)
2. cart.main --> cart.store: get(id)   3. cart.store --> cart.main: Item or None   4. cart.main --> Client: 200 ItemOut, or 404 Item not found
```
## Data
`Item(id: int, name: str, quantity: int, price_cents: int)`, held in a `CartStore` owned by the app instance; lost on restart.
## Integrations
| Dependency | Kind | Contract | Stand-in | Live switch | ADR |
|---|---|---|---|---|---|
| Add item API (served) | internal | docs/contracts/cart-items.yaml | - | - | ADR-0001 |
| Get item API (served, sprint 1) | internal | docs/contracts/cart-item-by-id.yaml | - | - | ADR-0002 |
## Quality tactics
| NFR | Target | Tactic | Where | Verified by |
|---|---|---|---|---|
| NFR-1 | 0 failing tests | a new app and store per test, no shared state or run-order dependence | cart.main, tests/conftest.py | unit sensor (`uv run pytest -q`) |
| NFR-2 | 0 failing sprint 0 tests | additive change only: new route and method; sprint 0 tests left unedited | cart.main, cart.store | unit sensor (`uv run pytest -q`) |
## Deployment
Local only (`make run`, one uvicorn worker, since each process holds its own cart): no deployment, external services or environment variables.
## Sprint history
| Sprint | Adds | Intents | ADRs |
|---|---|---|---|
| 0 | POST /cart/items, in-memory cart | add-cart-item | ADR-0001 |
| 1 | GET /cart/items/{item_id} | get-cart-item | ADR-0002 |
## Decisions
- ADR-0001 add-item wire format: accepted, sprint 0. ADR-0002 get-item wire format and id spelling: proposed, sprint 1.
- `create_app()` builds one `CartStore` per app (proposed at chart). Routes are `async def`; the store is thread-safe, with a `threading.Lock` held around id assignment and append (proposed at chart). `CartStore.get` reads under the same lock and returns None for ids below 1 (proposed at chart).
- Strict Pydantic types; name trimmed with Python's whitespace rules (proposed at chart). A name with an unpaired surrogate escape gets 422, nothing stored; the 422 handler keeps FastAPI's `detail` shape and makes such and non-finite `input` values serialisable (proposed at chart).
## Concerns
none
## Open questions
none
