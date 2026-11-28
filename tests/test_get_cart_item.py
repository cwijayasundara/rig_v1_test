from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from cart import store

URL = "/cart/items"
COFFEE: dict[str, object] = {"name": "Coffee beans", "quantity": 2, "price_cents": 850}
TEA: dict[str, object] = {"name": "Tea", "quantity": 1, "price_cents": 300}


def add(client: TestClient, item: dict[str, object]) -> dict[str, object]:
    """POST the item, require a 201 and return the stored item."""
    response = client.post(URL, json=item)
    assert response.status_code == 201
    body: dict[str, object] = response.json()
    return body


def read(client: TestClient, segment: str) -> Response:
    """GET one item; segment is the path segment as written in the URL."""
    response: Response = client.get(f"{URL}/{segment}")
    return response


def assert_item(response: Response, item: dict[str, object]) -> None:
    assert response.status_code == 200
    assert response.json() == item


def assert_not_found(response: Response) -> None:
    assert response.status_code == 404
    assert response.json() == {"detail": "Item not found"}


def assert_not_an_integer(response: Response, item_id: str) -> None:
    """item_id is the segment after percent-decoding, as the server saw it."""
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert isinstance(detail, list)
    assert detail[0]["type"] == "string_pattern_mismatch"
    assert detail[0]["loc"] == ["path", "item_id"]
    assert detail[0]["input"] == item_id


def test_b1_ac_2_1_reading_an_added_item_answers_the_adds_body(
    client: TestClient,
) -> None:
    added = add(client, COFFEE)

    response = read(client, "1")

    assert added == {"id": 1, **COFFEE}
    assert_item(response, added)


def test_b2_ac_2_4_each_of_two_items_is_read_by_its_own_id(
    client: TestClient,
) -> None:
    add(client, COFFEE)
    add(client, TEA)

    first = read(client, "1")
    second = read(client, "2")

    assert_item(first, {"id": 1, **COFFEE})
    assert_item(second, {"id": 2, **TEA})


def test_b3_ac_2_1_a_read_changes_nothing(client: TestClient) -> None:
    add(client, COFFEE)

    first = read(client, "1")
    second = read(client, "1")
    following = add(client, TEA)

    assert_item(first, {"id": 1, **COFFEE})
    assert_item(second, {"id": 1, **COFFEE})
    assert following == {"id": 2, **TEA}


def test_b5_ac_2_1_store_gets_during_adds_see_nothing_or_the_complete_item() -> None:
    """Regression check: a get that overlaps adds never sees another item."""
    cart = store.CartStore()
    ids = range(1, 201)

    def add_then_get(n: int) -> tuple[store.Item, store.Item | None]:
        added = cart.add(f"item-{n}", n, n * 100)
        return added, cart.get(added.id)

    with ThreadPoolExecutor(max_workers=20) as pool:
        writes = []
        reads = []
        for n in ids:
            writes.append(pool.submit(add_then_get, n))
            reads.append((n, pool.submit(cart.get, n)))
        results = [future.result() for future in writes]
        seen = [(i, future.result()) for i, future in reads]

    by_id = {added.id: added for added, _ in results}
    assert sorted(by_id) == list(ids)
    assert all(found == added for added, found in results)
    assert all(found is None or found == by_id[i] for i, found in seen)


def test_b5_ac_2_1_requests_during_adds_answer_404_or_the_complete_item(
    client: TestClient,
) -> None:
    """Regression check: concurrent requests through one client."""
    ids = range(1, 51)

    def add_then_read(n: int) -> tuple[dict[str, object], Response]:
        item: dict[str, object] = {
            "name": f"item-{n}",
            "quantity": n,
            "price_cents": n * 100,
        }
        added = add(client, item)
        return added, read(client, str(added["id"]))

    with ThreadPoolExecutor(max_workers=20) as pool:
        writes = []
        overlapping = []
        for n in ids:
            writes.append(pool.submit(add_then_read, n))
            overlapping.append((n, pool.submit(read, client, str(n))))
        results = [future.result() for future in writes]
        seen = [(i, future.result()) for i, future in overlapping]

    by_id = {added["id"]: added for added, _ in results}
    assert set(by_id) == set(ids)
    for added, after_add in results:
        assert_item(after_add, added)
    for i, during_adds in seen:
        if during_adds.status_code == 200:
            assert during_adds.json() == by_id[i]
        else:
            assert_not_found(during_adds)


def test_b6_ac_2_2_an_id_not_in_the_cart_is_404(client: TestClient) -> None:
    add(client, COFFEE)

    response = read(client, "999")

    assert_not_found(response)


def test_b6_ac_2_2_the_id_after_the_last_item_is_404(client: TestClient) -> None:
    add(client, COFFEE)

    response = read(client, "2")

    assert_not_found(response)


def test_b6_ac_2_2_any_id_on_an_empty_cart_is_404(client: TestClient) -> None:
    response = read(client, "1")

    assert_not_found(response)


@pytest.mark.parametrize("item_id", ["0", "-0", "-1", "-2"])
def test_b7_ac_2_2_zero_and_negative_ids_are_404(
    client: TestClient, item_id: str
) -> None:
    add(client, COFFEE)
    add(client, TEA)

    response = read(client, item_id)

    assert_not_found(response)


@pytest.mark.parametrize(
    "item_id", ["9" * 5000, "-" + "9" * 5000], ids=["positive", "negative"]
)
def test_b8_ac_2_2_a_5000_digit_id_is_404(client: TestClient, item_id: str) -> None:
    add(client, COFFEE)

    response = read(client, item_id)

    assert_not_found(response)


def test_b9_ac_2_1_leading_zeros_do_not_change_the_id(client: TestClient) -> None:
    add(client, COFFEE)
    add(client, TEA)

    response = read(client, "001")

    assert_item(response, {"id": 1, **COFFEE})


@pytest.mark.parametrize("item_id", ["abc", "1.5"])
def test_b10_ac_2_3_a_non_integer_id_is_422(client: TestClient, item_id: str) -> None:
    add(client, COFFEE)

    response = read(client, item_id)

    assert_not_an_integer(response, item_id)


@pytest.mark.parametrize(
    ("segment", "item_id"),
    [
        pytest.param("1.0", "1.0", id="decimal-point"),
        pytest.param("+1", "+1", id="plus-sign"),
        pytest.param("1_0", "1_0", id="underscore"),
        pytest.param("%201", " 1", id="leading-space"),
        pytest.param("1%20", "1 ", id="trailing-space"),
        pytest.param("1%0A", "1\n", id="trailing-newline"),
        pytest.param("-", "-", id="lone-minus"),
        pytest.param("--1", "--1", id="double-minus"),
        pytest.param("%D9%A1", "\N{ARABIC-INDIC DIGIT ONE}", id="non-ascii-digit"),
    ],
)
def test_b11_ac_2_5_ac_2_3_a_spelling_other_than_ascii_digits_is_422(
    client: TestClient, segment: str, item_id: str
) -> None:
    # Items 1 to 10, so a lenient integer parse of any spelling would find one.
    for _ in range(10):
        add(client, TEA)

    response = read(client, segment)

    assert_not_an_integer(response, item_id)
