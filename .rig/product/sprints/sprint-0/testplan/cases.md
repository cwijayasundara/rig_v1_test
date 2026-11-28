# Test cases, sprint 0

Data is synthetic and written inline in Expected. "raw" means the body is sent as a literal string. Every case is in tests/test_add_cart_item.py and starts with a new app.

| ID | Requirement | Intent | Behaviour | Level | Data | Expected | Access |
|---|---|---|---|---|---|---|---|
| TC-1 | FR-1, AC-1.1, DR-1 | add-cart-item | B1 | contract | - | Coffee beans, quantity 2, price_cents 850 on an empty cart: 201 and body exactly {"id":1,"name":"Coffee beans","quantity":2,"price_cents":850} | - |
| TC-2 | FR-1, DR-2 | add-cart-item | B2 | end-to-end | - | Three valid adds, the third sending "id":99: ids are 1, 2, 3 | - |
| TC-3 | FR-1, AC-1.2 | add-cart-item | B3 | end-to-end | - | Tea, quantity 1, price_cents 300 added twice: both 201, ids 1 and 2 | - |
| TC-4 | FR-1, AC-1.6, DR-3 | add-cart-item | B4 | contract | - | name "  Green  tea  " (two inner spaces): 201 with name "Green  tea" | - |
| TC-5 | FR-1, AC-1.7, DR-1, DR-2 | add-cart-item | B5 | contract | - | Valid item plus "id":42 and "colour":"red": 201, exactly four fields, id 1 | - |
| TC-6 | NFR-1 | add-cart-item | B6 | end-to-end | - | One add on each of two new apps: both return id 1; the whole suite has 0 failing tests | - |
| TC-7 | FR-1, AC-1.3 | add-cart-item | B7 | contract | - | name missing, 5, null, "", "   " (quantity 1, price_cents 1): each 422; the next valid add gets id 1 | - |
| TC-8 | FR-1, AC-1.4, DR-4 | add-cart-item | B8 | contract | - | quantity missing, 0, -1, "2", true, null, raw 2.0, 2.5, raw 1e1: each 422; then quantity 1 gives 201 with id 1 | - |
| TC-9 | FR-1, AC-1.5, DR-4 | add-cart-item | B9 | contract | - | price_cents missing, -1, "850", false, null, raw 850.0, 8.5: each 422; then price_cents 0 gives 201 with id 1 | - |
| TC-10 | FR-1, AC-1.8 | add-cart-item | B10 | end-to-end | - | On an empty cart: bad name, bad quantity, bad price_cents (each 422), then a valid add: 201 with id 1 | - |
| TC-11 | FR-1 | add-cart-item | B11 | contract | - | Raw bodies: empty, "{", "[]", "5", and NaN, Infinity, 1e400 as quantity and as price_cents: each 422 with a detail array, never 500; the next valid add gets id 1 | - |
| TC-12 | FR-1, DR-2 | add-cart-item | B12 | unit | - | 200 adds from 20 threads on one CartStore: ids are exactly 1 to 200 | - |
| TC-13 | FR-1, DR-2 | add-cart-item | B12 | end-to-end | - | 50 concurrent POSTs through one TestClient: all 201, ids are exactly 1 to 50 | - |
| TC-14 | FR-1 | add-cart-item | B11 | contract | - | Raw body {"name":"\ud800","quantity":1,"price_cents":1}: 422 with a detail array, never 500; the next valid add gets id 1 | - |
