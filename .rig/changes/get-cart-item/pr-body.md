## Review first

- Approved intent: chart-1 approved at cce250bd454b
- Highest consequence: tier 1, diff of 407 lines is over risk.maxLines (400); door: two-way
- Independent evidence: no hidden acceptance case ran; verify pass
- Remaining uncertainty: 2 item(s), first: No agent reviewed this change (tier 1): the sensors and the tests are the evidence.
- Differential: not applicable
- Read in this order: src/cart/main.py (source, 24 lines); src/cart/store.py (source, 6 lines); tests/test_get_cart_item.py (test, 229 lines); .rig/changes/get-cart-item/plan.md (other, 59 lines); .rig/changes/get-cart-item/spec.md (other, 37 lines); .rig/changes/get-cart-item/evidence/runs.jsonl (other, 28 lines); .rig/changes/get-cart-item/intent.md (other, 14 lines); .rig/changes/get-cart-item/review.md (other, 14 lines); and 5 more
- Flags: 
  - plan amendment c286300 feat(get-cart-item): add GET /cart/items/{item_id}

## Why the change

A developer can add an item to the cart but cannot read it back (FR-2, building on sprint 0).

## Behaviours

- B1 (FR-2, AC-2.1): after an item was added, `GET /cart/items/{item_id}` with its id answers 200 with the same body the add returned.
- B2 (FR-2, AC-2.4): after two different items were added, reading each by its id answers that item and not the other.
- B3 (FR-2, AC-2.1): a read changes nothing: reading the same id again answers the same body, and the next add gets the next id (proposed at chart).
- B4 (NFR-2): the existing sprint 0 tests still pass, unchanged, with 0 failing sprint 0 tests, so the add endpoint behaves as before [sensor: unit].
- B5 (FR-2, AC-2.1): reads that arrive while items are being added answer either 404 or 200 with the complete item of that id, never a partial or different item; once an add has answered 201, reading its id answers 200 (proposed at chart).
- B6 (FR-2, AC-2.2): an integer id that is not in the cart, including any id on an empty cart, answers 404 with `{"detail": "Item not found"}`.
- B7 (FR-2, AC-2.2): `0`, `-0` and negative ids such as `-1` answer 404 with `{"detail": "Item not found"}`, also when the cart holds items (proposed at chart).
- B8 (FR-2, AC-2.2): a very long digit string (5000 digits, with or without a leading "-") answers 404 with `{"detail": "Item not found"}`, never 422 or 500 (proposed at chart).
- B9 (FR-2, AC-2.1): leading zeros do not change the integer: `001` reads item 1 (proposed at chart).
- B10 (FR-2, AC-2.3): an item_id that is not an integer, such as `abc` or `1.5`, answers 422 with FastAPI's default body, a `detail` array.
- B11 (FR-2, AC-2.5): an item_id not written as ASCII digits with an optional leading "-" is treated as not an integer and answers 422, never 200: `1.0`, `+1`, `1_0`, `" 1"`, `"1 "`, `"1\n"`, `-`, `--1` and non-ASCII digits such as `١` (proposed at chart).
- B12 (NFR-2): unchanged: `GET /openapi.json` answers 200 with `info.title` "Simple Shopping Cart API", as `tests/test_smoke.py` asserts [sensor: unit]

## Plan changes after build

- c286300 feat(get-cart-item): add GET /cart/items/{item_id}

## Blast radius

- src/cart/main.py
- src/cart/store.py
- tests/test_get_cart_item.py

Door: two-way

## Dependents (computed)

3 file(s) outside the diff import the changed code, within two hops, by a static search of the import lines.

Existing tests that import the changed code, the regression set (3):
- tests/conftest.py (via src/cart/main.py)
- tests/test_add_cart_item.py (via src/cart/main.py)
- tests/test_smoke.py (via src/cart/main.py)

## Risk

Tier 1

- diff of 407 lines is over risk.maxLines (400)

## How to revert

Revert the change: `git revert <sha>` for a plain commit on the trunk, or `git revert -m 1 <merge sha>` for a merge commit.

## What the checks would miss

No agent reviewed this change (tier 1): the sensors and the tests are the evidence.
- proof: exempt, no app.json and no holdout cases for this change

## Evidence

verify: pass on tree ae63f6aad29d8b9b (no blocking sensors)

Red proof: the change's tests ran on the base code and failed (exit 1, `uv run pytest -q`):

```
FAILED tests/test_get_cart_item.py::test_b11_ac_2_5_ac_2_3_a_spelling_other_than_ascii_digits_is_422[trailing-space]
FAILED tests/test_get_cart_item.py::test_b11_ac_2_5_ac_2_3_a_spelling_other_than_ascii_digits_is_422[trailing-newline]
FAILED tests/test_get_cart_item.py::test_b11_ac_2_5_ac_2_3_a_spelling_other_than_ascii_digits_is_422[lone-minus]
FAILED tests/test_get_cart_item.py::test_b11_ac_2_5_ac_2_3_a_spelling_other_than_ascii_digits_is_422[double-minus]
FAILED tests/test_get_cart_item.py::test_b11_ac_2_5_ac_2_3_a_spelling_other_than_ascii_digits_is_422[non-ascii-digit]
26 failed, 48 passed, 1 warning in 1.70s
```

Checks on the head tree (the latest verify's run of each):

- lint: pass, `All checks passed!`
- types: pass, `Success: no issues found in 8 source files`
- unit: pass, `74 passed, 1 warning in 1.66s`
- layers: not run here, `layers: not enforced here (no approved layers config)`
- duplication: pass, `0`
- sast: not run here, `sast: Semgrep does not run here (missing or broken), so CI scans this change (pipx install semgrep to scan locally)`
- audit: pass, `No known vulnerabilities found`

Every behaviour (B1, B2, B3, B4, B5, B6, B7, B8, B9, B10, B11, B12) is named by a test this change adds or edits or traced by a blocking sensor (B4, B12).

Tests frozen at b080597 by the test writer

Rests on values nobody at the client said: B3 (marked), B5 (marked), B7 (marked), B8 (marked), B9 (marked), B11 (cites AC-2.5). Ask the owner to confirm them before merging.

## Check before approving

Answer these in your approving review, one line each (`Q1: <answer>`, 10+ characters; CI checks they are there; a sample of merged changes is audited):

Q1: What breaks if `_to_id` in src/cart/main.py returns early?
Q2: Which behaviour (B1, B2, B3, B4, B5, B6, B7, B8, B9, B10, B11, B12) does src/cart/main.py serve?
Q3: Which test fails if src/cart/main.py line 2 are reverted?

## Agents

- general-purpose on sonnet: DONE, 56070 tokens, 24 tool uses, 1.1 min

Total: 1 launches, 56070 tokens, 1.1 min

## Special things to note
- No lock in `CartStore.get`, unlike the chart's Design row: the list only grows and items are frozen, so no test could prove one. The B5 tests are regression checks.
- `item_id` is checked as text against `^-?[0-9]+$`, so OpenAPI shows it as a string (ADR-0002).
- Proposed at start: the 422 type and location assertions, and the `curl` run of S1 and S2 (both behaved as specified against `make run`).

## Change outline
```text
src/cart/
  main.py    + GET /cart/items/{item_id}: 200 / 404 "Item not found" / 422; _to_id()
  store.py   + CartStore.get(item_id) -> Item | None
tests/
  test_get_cart_item.py   B1-B3, B5-B11
```
