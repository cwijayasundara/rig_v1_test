# Requirements: add-cart-item

<!-- Copied by rig from .rig/product/sprints/sprint-0/requirements.md, the PRD's own words: never edit it; a behaviour must not contradict it. -->

- AC-1.1 [rule] prd.md:41 "WHEN POST /cart/items receives a valid name, quantity and price_cents THE SYSTEM SHALL respond 201 with the stored item, including its new id"
- AC-1.2 [rule] prd.md:42 "WHEN two items with identical name, quantity and price_cents are added THE SYSTEM SHALL store two separate items with different ids"
- AC-1.3 [rule] prd.md:43 "WHEN name is missing, not a string, empty or only whitespace THE SYSTEM SHALL respond 422 and store nothing"
- AC-1.4 [rule] prd.md:44 "WHEN quantity is missing, not a JSON integer, or below 1 THE SYSTEM SHALL respond 422 and store nothing"
- AC-1.5 [rule] prd.md:45 "WHEN price_cents is missing, not a JSON integer, or below 0 THE SYSTEM SHALL respond 422 and store nothing"
- AC-1.6 [rule] prd.md:46 "WHEN name has leading or trailing whitespace THE SYSTEM SHALL respond 201 with the name trimmed"
- AC-1.7 [rule] prd.md:47 "WHEN a valid request also contains id or any other unknown field THE SYSTEM SHALL ignore it and respond 201 with the four item fields and a server-assigned id"
- AC-1.8 [rule] prd.md:48 "WHEN a valid item is added after rejected requests to an empty cart THE SYSTEM SHALL give it id 1 (this is how "store nothing" is checked)"
- DR-1 [rule] prd.md:52 "An item has exactly four fields: id (integer), name (string), quantity (integer) and price_cents (integer)."
- DR-2 [rule] prd.md:53 "id is assigned by the server, starts at 1, increases by 1 for each stored item and is never taken from the request."
- DR-3 [rule] prd.md:54 "name is stored with leading and trailing whitespace removed."
- DR-4 [rule] prd.md:55 "quantity is at least 1 and price_cents is at least 0."
- NFR-1 [rule] prd.md:61 "NFR-1 | quality | the automated tests pass | 0 failing tests | unit"
