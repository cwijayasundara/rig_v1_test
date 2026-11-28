verdict: pass
## Findings
- [severity: medium] [category: tests] tests/test_add_cart_item.py:242: neither B12 test fails when the lock in CartStore.add (src/cart/store.py:21) is removed; a lock-free store passed 50 of 50 unit runs → make the race happen on purpose in the unit test, so removing the lock reliably gives duplicate ids → fixed (confirmed)
- [severity: medium] [category: abstraction] src/cart/schemas.py:7: value.encode() is used as a surrogate check through its side effect → give the check its own named function → fixed (confirmed)

## Dismissed
- src/cart/main.py:25 the request parameter of the handler is unused → dismissed: the reviewer's own note and the code show FastAPI calls an exception handler with (request, error), so the parameter is required
- None of the new public names is missing from the intent's ## Design or plan.md ## Interfaces → dismissed: the reviewer reports no problem here

## Deferred
- The change's .rig/changes/add-cart-item/intent.md has no ## Design or ## Interfaces section; those exist only in the sprint intent.

## Unverifiable
- A body that is not UTF-8, or that holds a JSON integer with more than about 4300 digits, answers 400 with a string detail, not the 422 detail array. B11 covers only UTF-8 text → settle by: a spec decision plus a contract-level test.
- Very large quantity or price_cents values (such as 10^29) are accepted and stored, and a name of "\u{0}" is accepted. No B-number or PRD row bounds these → settle by: a product decision on limits.
- Scenario S1 with curl against make run → settle by: running the journey.

## Pre-existing

## One thing
- The lock is what makes B12 true, so a test must fail without it.
