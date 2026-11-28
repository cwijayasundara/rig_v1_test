# Add an item to the cart: implementation plan
**Goal:** `POST /cart/items` stores a valid item in one in-memory cart; invalid input is 422 and stores nothing.
**Architecture:** `cart.main` validates with `cart.schemas` and stores through `cart.store` (.rig/product/architecture.md).
**Tech stack:** Python 3.12, FastAPI, pytest with TestClient, mypy strict. **Spec:** .rig/changes/add-cart-item/spec.md
**Constraints:** no new dependency; no floats for money; `cart.store` imports no FastAPI or Pydantic; no module-level store; test names carry B-numbers.

## Files
- src/cart/store.py (new)
- src/cart/schemas.py (new)
- src/cart/main.py (edit)
- tests/conftest.py (new)
- tests/test_add_cart_item.py (new)

## Interfaces
Parts and their limits: the intent's `## Design` rows. HTTP shape: docs/contracts/cart-items.yaml.
- store: `@dataclass(frozen=True) class Item(id: int, name: str, quantity: int, price_cents: int)`; `CartStore.add(name: str, quantity: int, price_cents: int) -> Item`, a `threading.Lock` around id assignment and append.
- schemas: `NewItem(name, quantity, price_cents)`: strict str, stripped, min length 1, no unpaired surrogate; strict int `ge=1`; strict int `ge=0`; extra fields ignored. `ItemOut(id, name, quantity, price_cents)`.
- main: `create_app() -> FastAPI` (own `CartStore`, `async def` route, status 201, `RequestValidationError` handler keeping `{"detail": [...]}` with non-finite and surrogate `input` made serialisable); `app = create_app()`; title unchanged.
- conftest: fixture `client() -> TestClient` on a new `create_app()`.

## Phases
- [x] Phase 1: add a valid item end to end (B1, B2, B3, B5, B6)
  - Write the tests and `client` fixture; see them fail; implement with plain `str`/`int` fields and no validation; `make test lint types` green; commit.
- [x] Phase 2: reject bad fields (B10, B4, B7, B8, B9)
  - Write the B10 test first (name `""`, quantity 0, price_cents -1, then a valid add gets id 1) and see it fail; then B4/B7 tests and the name type; then B8/B9 tests and the integer types; green; commit.
- [x] Phase 3: hostile bodies and simultaneous adds (B11, B12)
  - Write the raw-body and concurrency tests; see B11 fail; add the 422 handler and the lock; green; try S1 with `curl` against `make run`; commit.

## Tests
All in tests/test_add_cart_item.py; data and expected values as in the sprint's testplan/cases.md (TC-1 to TC-14).
- B1 contract: 201, body exactly `{"id":1,"name":"Coffee beans","quantity":2,"price_cents":850}`
- B2 end-to-end: three adds, the third sending `"id":99`, give ids 1, 2, 3
- B3 end-to-end: two identical adds give 201 with ids 1 and 2
- B4 contract: `"  Green  tea  "` is returned as `"Green  tea"`
- B5 contract: `id` 42 and `colour` ignored; exactly four fields, id 1
- B6 end-to-end: two new apps each give id 1
- B7 contract: name missing, 5, null, "", "   " each 422; next valid add is id 1
- B8 contract: quantity missing, 0, -1, "2", true, null, raw 2.0, 2.5, 1e1 each 422; 1 gives 201, id 1
- B9 contract: price_cents missing, -1, "850", false, null, raw 850.0, 8.5 each 422; 0 gives 201, id 1
- B10 end-to-end: after three rejected requests a valid add gets id 1
- B11 contract: empty, `{`, `[]`, `5`, NaN/Infinity/1e400 in both integers, a lone-surrogate name (TC-14): 422 with a `detail` list; next add is id 1
- B12 unit and end-to-end: 200 adds from 20 threads give ids 1 to 200; 50 concurrent POSTs give 201 and ids 1 to 50

## Contracts
none

## Verification
- `make test`
- `make lint`
- `make types`

## Review focus
- The B12 store test can pass by timing without the lock: read the code for it.
- Not specified and not tested: a body that is not UTF-8, a very large integer, a very long name. None may answer 500.

## Decisions
- One implementation commit instead of one per phase: the commit hook runs the whole suite, and the frozen tests of later phases are red until they are built.
- Kept the chart's files, interfaces and task order; its tasks are grouped into three phases.
- The cart contract and examples were added at chart and are frozen.
- The existing smoke test keeps its expectation unchanged.

## Open questions
none
