## Review first

- Approved intent: chart-0 approved at 273423e5424d
- Highest consequence: tier 2, test re-frozen: hand-off; door: two-way
- Independent evidence: no hidden acceptance case ran; verify pass
- Remaining uncertainty: 5 item(s), first: A body that is not UTF-8, or that holds a JSON integer with more than about 4300 digits, answers 400 with a string detail, not the 422 detail array. B11 covers only UTF-8 text → settle by: a spec decision plus a contract-level test.
- Differential: not applicable
- Interrogation: not run
- Read in this order: src/cart/main.py (source, 48 lines); src/cart/schemas.py (source, 34 lines); src/cart/store.py (source, 24 lines); tests/test_add_cart_item.py (test, 282 lines); tests/conftest.py (test, 10 lines); .rig/changes/add-cart-item/plan.md (other, 63 lines); .rig/changes/add-cart-item/evidence/runs.jsonl (other, 53 lines); .rig/changes/add-cart-item/spec.md (other, 36 lines); and 9 more
- Flags: 
  - tier 2 change: no interrogation recorded
  - re-frozen: review finding: neither B12 test failed without the lock in CartStore.add; added a test that does (nothing removed or loosened)
  - plan amendment 0e9c7f4 feat(add-cart-item): add POST /cart/items with validation

## Why the change

A developer calling the API needs to put an item into the one cart; the service has no route for it yet.

## Behaviours

- B1 (FR-1, AC-1.1, DR-1): `POST /cart/items` with a valid name, quantity and price_cents answers 201 with the stored item, including its new id; the body has exactly four fields, `id` (integer), `name` (string), `quantity` (integer) and `price_cents` (integer).
- B2 (FR-1, DR-2): `id` is assigned by the server, starts at 1, increases by 1 for each stored item and is never taken from the request.
- B3 (FR-1, AC-1.2): two adds with identical name, quantity and price_cents store two separate items with different ids.
- B4 (FR-1, AC-1.6, DR-3): a name with leading or trailing whitespace answers 201 and is stored and returned with that whitespace removed; inner whitespace is kept (proposed at chart).
- B5 (FR-1, AC-1.7, DR-1, DR-2): a valid request that also contains `id` or any other unknown field answers 201, ignoring it, with the four item fields and a server-assigned id.
- B6 (NFR-1): each app built by `create_app()` starts with an empty cart and first id 1, and the automated tests have 0 failing tests.
- B7 (FR-1, AC-1.3): a name that is missing, not a string, empty or only whitespace answers 422 and stores nothing.
- B8 (FR-1, AC-1.4, DR-4): a quantity that is missing, not a JSON integer, or below 1 answers 422 and stores nothing; 1 is accepted.
- B9 (FR-1, AC-1.5, DR-4): a price_cents that is missing, not a JSON integer, or below 0 answers 422 and stores nothing; 0 is accepted.
- B10 (FR-1, AC-1.8): a valid item added after rejected requests to an empty cart gets id 1.
- B11 (FR-1): a body that is absent, is UTF-8 text but not valid JSON, is not a JSON object, or has `NaN`, `Infinity` or `1e400` as quantity or price_cents, or has a name holding an unpaired surrogate escape (such as `\ud800`), answers 422 (never 500) with a `detail` array and stores nothing (proposed at chart).
- B12 (FR-1, DR-2): adds that arrive at the same moment lose no item and never get the same id; N such adds to an empty cart get exactly the ids 1 to N (proposed at chart).
- B13 (NFR-1): unchanged: `GET /openapi.json` answers 200 with `info.title` "Simple Shopping Cart API", as `tests/test_smoke.py` asserts [sensor: unit]

## Plan changes after build

- 0e9c7f4 feat(add-cart-item): add POST /cart/items with validation

## Blast radius

- src/cart/main.py
- src/cart/schemas.py
- src/cart/store.py
- tests/conftest.py
- tests/test_add_cart_item.py

Door: two-way

## Dependents (computed)

1 file(s) outside the diff import the changed code, within two hops, by a static search of the import lines.

Existing tests that import the changed code, the regression set (1):
- tests/test_smoke.py (via src/cart/main.py)

## Risk

Tier 2

- test re-frozen: hand-off
- test re-frozen: review finding: neither B12 test failed without the lock in CartStore.add; added a test that does (nothing removed or loosened)
- 2 findings dismissed by the builder
- 3 items the reviewer could not verify
- diff of 571 lines is over risk.maxLines (400)
- two reviewers, one a code owner, recommended; enforce it in branch protection

## How to revert

Revert the change: `git revert <sha>` for a plain commit on the trunk, or `git revert -m 1 <merge sha>` for a merge commit.

## What the checks would miss

- A body that is not UTF-8, or that holds a JSON integer with more than about 4300 digits, answers 400 with a string detail, not the 422 detail array. B11 covers only UTF-8 text → settle by: a spec decision plus a contract-level test.
- Very large quantity or price_cents values (such as 10^29) are accepted and stored, and a name of "\u{0}" is accepted. No B-number or PRD row bounds these → settle by: a product decision on limits.
- Scenario S1 with curl against make run → settle by: running the journey.
- general-purpose (opus): the only finding sits in a frozen test file, so fixing it needs a person to approve a test change
- proof: exempt, no app.json and no holdout cases for this change

## Evidence

verify: pass on tree f6dd7218f8911cb0 (no blocking sensors)

Red proof: the change's tests ran on the base code and failed (exit 4, `uv run pytest -q`):

```
E   ImportError: cannot import name 'create_app' from 'cart.main' (/private/var/folders/mb/1p2b7y8n4lsdjfs7clvxf3080000gn/T/rig-red-DhTqdH/src/cart/main.py)
```

Weak red: the tests failed on a missing import, a missing symbol or a collection error, not an assertion. It shows they need the new code, not which behaviour fails without it.

Checks on the head tree (the latest verify's run of each):

- lint: pass, `All checks passed!`
- types: pass, `Success: no issues found in 7 source files`
- unit: pass, `48 passed, 1 warning in 1.36s`
- layers: not run here, `layers: not enforced here (no approved layers config)`
- duplication: pass, `0`
- sast: not run here, `sast: Semgrep does not run here (missing or broken), so CI scans this change (pipx install semgrep to scan locally)`
- audit: pass, `No known vulnerabilities found`

Every behaviour (B1, B2, B3, B4, B5, B6, B7, B8, B9, B10, B11, B12, B13) is named by a test this change adds or edits or traced by a blocking sensor (B13).

Tests frozen at 7f82b69 by the test writer
re-frozen: review finding: neither B12 test failed without the lock in CartStore.add; added a test that does (nothing removed or loosened)

Claims: 2 finding(s), 0 with a Repro.

Rests on values nobody at the client said: B4 (marked), B11 (marked), B12 (marked). Ask the owner to confirm them before merging.

## Check before approving

Answer these in your approving review, one line each (`Q1: <answer>`, 10+ characters; CI checks they are there; a sample of merged changes is audited):

Q1: What breaks if `_json_safe` in src/cart/main.py returns early?
Q2: Which behaviour (B1, B2, B3, B4, B5, B6, B7, B8, B9, B10, B11, B12, B13) does src/cart/main.py serve?
Q3: Which test fails if src/cart/main.py line 1 are reverted?

## Agents

- general-purpose on sonnet: DONE, 59592 tokens, 38 tool uses, 1.5 min
- general-purpose on opus: DONE_WITH_CONCERNS, 68100 tokens, 26 tool uses, 1.2 min
- general-purpose on sonnet: DONE, 40716 tokens, 11 tool uses, 0.6 min
- general-purpose on opus: DONE, 42344 tokens, 12 tool uses, 0.3 min

Total: 4 launches, 210752 tokens, 3.6 min

## Special things to note
- The frozen tests were re-frozen once: a test was added so that removing the lock in `CartStore.add` now fails the suite (nothing removed or loosened). That test takes about 1 second.
- Not specified: a non-UTF-8 body, or an integer of more than about 4300 digits, answers 400 with a string `detail`; very large integers and very long names are accepted.
- `README.md` and `CLAUDE.md` still call the app a walking skeleton; they are outside this change's blast radius.

## Change outline
```text
src/cart/
  main.py      create_app(): own CartStore, POST /cart/items (201), JSON-safe 422 handler
  schemas.py   NewItem (strict, trimmed, bounded), ItemOut
  store.py     Item, CartStore.add() under a lock
tests/
  conftest.py            a new app per test
  test_add_cart_item.py  B1-B12
```
