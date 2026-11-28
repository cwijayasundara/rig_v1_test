---
sprint: 0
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
  main --> schemas[cart.schemas]
  main --> store[cart.store]
```
```text
[Client] --HTTP JSON--> [cart.main] --> [cart.schemas]
                             +-------> [cart.store]
```
## Code structure
```text
src/cart/main.py         # app (built); create_app, route, 422 handler (sprint 0, planned)
src/cart/schemas.py      # request and response models (sprint 0, planned)
src/cart/store.py        # Item and CartStore (sprint 0, planned)
tests/
  test_smoke.py          # walking skeleton (built)
  conftest.py            # a new app per test (sprint 0, planned)
  test_add_cart_item.py  # add-cart-item behaviours (sprint 0, planned)
```
## Containers and modules
| Module | Responsibility | Must not |
|---|---|---|
| cart.main | composition root and HTTP mapping | hold a module-level store |
| cart.schemas | validate input, shape output | assign ids or hold state |
| cart.store | assign ids, keep items, thread-safe | import FastAPI or Pydantic |
## Key flows
```mermaid
sequenceDiagram
  Client->>cart.main: POST /cart/items
  cart.main->>cart.schemas: validate NewItem (invalid: 422, stop)
  cart.main->>cart.store: add(name, quantity, price_cents)
  cart.main-->>Client: 201 ItemOut with the new id
```
```text
1. Client --> cart.main: POST /cart/items  2. cart.main --> cart.schemas: validate (invalid: 422, stop)
3. cart.main --> cart.store: add           4. cart.main --> Client: 201 ItemOut with the new id
```
## Data
`Item(id: int, name: str, quantity: int, price_cents: int)`, held in a `CartStore` owned by the app instance; lost on restart.
## Integrations
| Dependency | Kind | Contract | Stand-in | Live switch | ADR |
|---|---|---|---|---|---|
| Cart HTTP API (served) | internal | docs/contracts/cart-items.yaml | - | - | ADR-0001 |
## Quality tactics
| NFR | Target | Tactic | Where | Verified by |
|---|---|---|---|---|
| NFR-1 | 0 failing tests | a new app and store per test, no shared state or run-order dependence | cart.main, tests/conftest.py | unit sensor (`uv run pytest -q`) |
## Deployment
Local only (`make run`, one uvicorn worker, since each process holds its own cart): no deployment, external services or environment variables.
## Sprint history
| Sprint | Adds | Intents | ADRs |
|---|---|---|---|
| 0 | POST /cart/items, in-memory cart | add-cart-item | ADR-0001 |
## Decisions
- ADR-0001 add-item wire format: proposed, sprint 0.
- `create_app()` builds one `CartStore` per app (proposed at chart).
- The route is `async def`; `CartStore.add` is thread-safe, with a `threading.Lock` (stdlib, no new dependency) held around id assignment and append (proposed at chart).
- Strict Pydantic types; name trimmed with Python's whitespace rules (proposed at chart).
- A name with an unpaired surrogate escape gets 422, nothing stored; the 422 handler keeps FastAPI's `detail` shape and makes such and non-finite `input` values serialisable (proposed at chart).
## Concerns
none
## Open questions
none
