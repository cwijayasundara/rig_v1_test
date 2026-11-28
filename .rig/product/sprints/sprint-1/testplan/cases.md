# Test cases

| ID | Requirement | Intent | Behaviour | Level | Data | Expected | Access |
|---|---|---|---|---|---|---|---|
| TC-1 | FR-2, AC-2.1 | get-cart-item | B1 | contract | - | add {"name":"Coffee beans","quantity":2,"price_cents":850}, GET /cart/items/1: 200, body equals the add's body | - |
| TC-2 | FR-2, AC-2.4 | get-cart-item | B2 | end-to-end | - | add Coffee beans and Tea; GET 1 and 2 each answer 200 with their own item only | - |
| TC-3 | FR-2, AC-2.1 | get-cart-item | B3 | end-to-end | - | two GETs of id 1 answer the same body; the next add gets id 2 | - |
| TC-4 | NFR-2 | get-cart-item | B4 | unit | - | `uv run pytest -q`: 0 failing sprint 0 tests, `tests/test_add_cart_item.py` and `tests/test_smoke.py` unedited | - |
| TC-5 | FR-2, AC-2.1 | get-cart-item | B5 | unit | - | threads add and get on one CartStore: every get is None or the complete item of that id; an added id is always found | - |
| TC-6 | FR-2, AC-2.1 | get-cart-item | B5 | end-to-end | - | concurrent POSTs and GETs: each GET is 404 or the full item of that id; after its 201, GET answers 200 | - |
| TC-7 | FR-2, AC-2.2 | get-cart-item | B6 | contract | - | GET 999 with one item, and GET 1 on an empty cart: 404, body exactly {"detail":"Item not found"} | - |
| TC-8 | FR-2, AC-2.2 | get-cart-item | B7 | contract | - | with two items, GET 0, -0, -1, -2: each 404 {"detail":"Item not found"} | - |
| TC-9 | FR-2, AC-2.2 | get-cart-item | B8 | contract | - | 5000 nines, and "-" plus 5000 nines: 404 {"detail":"Item not found"} | - |
| TC-10 | FR-2, AC-2.1 | get-cart-item | B9 | contract | - | GET 001 after one add: 200 with item 1 | - |
| TC-11 | FR-2, AC-2.3 | get-cart-item | B10 | contract | - | GET abc and 1.5: 422 with a `detail` array | - |
| TC-12 | FR-2, AC-2.5, AC-2.3 | get-cart-item | B11 | contract | - | with items 1 to 10, URL segments 1.0, +1, 1_0, %201, 1%20, 1%0A, -, --1, %D9%A1: each 422 with a `detail` array | - |
