# Requirements: get-cart-item

<!-- Copied by rig from .rig/product/sprints/sprint-1/requirements.md, the PRD's own words: never edit it; a behaviour must not contradict it. -->

- AC-2.1 [rule] prd.md:38 "Given an item was added, when GET /cart/items/{item_id} is called with its id, then the response is 200 with the same body the add returned"
- AC-2.2 [rule] prd.md:39 "WHEN GET /cart/items/{item_id} is called with an integer id that is not in the cart THE SYSTEM SHALL respond 404 with {"detail": "Item not found"}"
- AC-2.3 [rule] prd.md:40 "WHEN item_id is not an integer THE SYSTEM SHALL respond 422"
- AC-2.4 [rule] prd.md:41 "Given two different items were added, when each is read by its id, then each response is that item and not the other"
- AC-2.5 [rule, proposed] prd.md:42 "WHEN item_id is not written as ASCII digits with an optional leading "-" (for example "1.0", "+1" or "1_0") THE SYSTEM SHALL treat it as not an integer and respond 422"
- NFR-2 [rule] prd.md:52 "NFR-2 | quality | existing sprint 0 tests still pass | 0 failing sprint 0 tests | unit"
