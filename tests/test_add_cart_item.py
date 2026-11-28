import json
import random
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import suppress

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from cart import store
from cart.main import create_app

URL = "/cart/items"
VALID: dict[str, object] = {"name": "Tea", "quantity": 1, "price_cents": 300}
MISSING = object()


def add(client: TestClient, **fields: object) -> Response:
    """POST a valid item with the given fields replaced, or left out if MISSING."""
    body = {k: v for k, v in (VALID | fields).items() if v is not MISSING}
    response: Response = client.post(URL, json=body)
    return response


def add_raw(client: TestClient, content: bytes) -> Response:
    headers = {"content-type": "application/json"}
    response: Response = client.post(URL, content=content, headers=headers)
    return response


def raw_item(
    name: str = '"Tea"', quantity: str = "1", price_cents: str = "300"
) -> bytes:
    """A body whose values are the given JSON source text, sent literally."""
    text = f'{{"name":{name},"quantity":{quantity},"price_cents":{price_cents}}}'
    return text.encode()


def assert_rejected_and_nothing_stored(client: TestClient, response: Response) -> None:
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)
    following = add(client)
    assert following.status_code == 201
    assert following.json()["id"] == 1


def test_b1_ac_1_1_valid_add_answers_201_with_the_four_field_item(
    client: TestClient,
) -> None:
    response = client.post(
        URL, json={"name": "Coffee beans", "quantity": 2, "price_cents": 850}
    )

    assert response.status_code == 201
    body = response.json()
    assert body == {"id": 1, "name": "Coffee beans", "quantity": 2, "price_cents": 850}
    assert type(body["id"]) is int
    assert type(body["quantity"]) is int
    assert type(body["price_cents"]) is int


def test_b2_ids_start_at_1_increase_by_1_and_ignore_the_requested_id(
    client: TestClient,
) -> None:
    responses = [add(client), add(client), add(client, id=99)]

    assert [r.status_code for r in responses] == [201, 201, 201]
    assert [r.json()["id"] for r in responses] == [1, 2, 3]


def test_b3_ac_1_2_identical_adds_store_two_items_with_different_ids(
    client: TestClient,
) -> None:
    first = add(client)
    second = add(client)

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json() == {"id": 1, "name": "Tea", "quantity": 1, "price_cents": 300}
    assert second.json() == {"id": 2, "name": "Tea", "quantity": 1, "price_cents": 300}


def test_b4_ac_1_6_outer_whitespace_is_removed_and_inner_is_kept(
    client: TestClient,
) -> None:
    response = add(client, name="  Green  tea  ")

    assert response.status_code == 201
    assert response.json()["name"] == "Green  tea"


def test_b4_ac_1_6_any_padded_name_is_returned_as_its_unpadded_core(
    client: TestClient,
) -> None:
    seed = 20260
    print(f"seed={seed}")
    rng = random.Random(seed)
    for _ in range(200):
        inner = "".join(rng.choices("ab \t", k=rng.randint(0, 6)))
        core = f"x{inner}y"
        left, right = ("".join(rng.choices(" \t\r\n", k=3)) for _ in range(2))

        response = add(client, name=left + core + right)

        assert response.status_code == 201
        assert response.json()["name"] == core


def test_b5_ac_1_7_id_and_unknown_fields_are_ignored(client: TestClient) -> None:
    response = add(client, id=42, colour="red")

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "name": "Tea",
        "quantity": 1,
        "price_cents": 300,
    }


def test_b6_each_new_app_starts_with_an_empty_cart_and_id_1() -> None:
    first = add(TestClient(create_app()))
    second = add(TestClient(create_app()))

    assert first.json()["id"] == 1
    assert second.json()["id"] == 1


@pytest.mark.parametrize(
    "name",
    [MISSING, 5, None, "", "   "],
    ids=["missing", "number", "null", "empty", "whitespace"],
)
def test_b7_ac_1_3_bad_name_is_422_and_stores_nothing(
    client: TestClient, name: object
) -> None:
    response = add(client, name=name)

    assert_rejected_and_nothing_stored(client, response)


@pytest.mark.parametrize(
    "quantity",
    [MISSING, 0, -1, "2", True, None, 2.5],
    ids=["missing", "zero", "negative", "string", "true", "null", "fraction"],
)
def test_b8_ac_1_4_bad_quantity_is_422_and_stores_nothing(
    client: TestClient, quantity: object
) -> None:
    response = add(client, quantity=quantity)

    assert_rejected_and_nothing_stored(client, response)


@pytest.mark.parametrize("literal", ["2.0", "1e1"])
def test_b8_ac_1_4_quantity_with_fraction_or_exponent_is_422(
    client: TestClient, literal: str
) -> None:
    response = add_raw(client, raw_item(quantity=literal))

    assert_rejected_and_nothing_stored(client, response)


def test_b8_ac_1_4_quantity_1_is_accepted(client: TestClient) -> None:
    response = add(client, quantity=1)

    assert response.status_code == 201
    assert response.json()["id"] == 1
    assert response.json()["quantity"] == 1


@pytest.mark.parametrize(
    "price_cents",
    [MISSING, -1, "850", False, None, 8.5],
    ids=["missing", "negative", "string", "false", "null", "fraction"],
)
def test_b9_ac_1_5_bad_price_cents_is_422_and_stores_nothing(
    client: TestClient, price_cents: object
) -> None:
    response = add(client, price_cents=price_cents)

    assert_rejected_and_nothing_stored(client, response)


def test_b9_ac_1_5_price_cents_with_a_fraction_of_zero_is_422(
    client: TestClient,
) -> None:
    response = add_raw(client, raw_item(price_cents="850.0"))

    assert_rejected_and_nothing_stored(client, response)


def test_b9_ac_1_5_price_cents_0_is_accepted(client: TestClient) -> None:
    response = add(client, price_cents=0)

    assert response.status_code == 201
    assert response.json()["id"] == 1
    assert response.json()["price_cents"] == 0


def test_b10_ac_1_8_valid_add_after_rejected_requests_gets_id_1(
    client: TestClient,
) -> None:
    rejected = [
        add(client, name=""),
        add(client, quantity=0),
        add(client, price_cents=-1),
    ]

    response = add(client)

    assert [r.status_code for r in rejected] == [422, 422, 422]
    assert response.status_code == 201
    assert response.json()["id"] == 1


@pytest.mark.parametrize(
    "content",
    [
        pytest.param(b"", id="absent"),
        pytest.param(b"{", id="invalid-json"),
        pytest.param(b"[]", id="array"),
        pytest.param(b"5", id="number"),
        pytest.param(json.dumps("Tea").encode(), id="string"),
        pytest.param(b"null", id="null"),
        pytest.param(raw_item(quantity="NaN"), id="quantity-nan"),
        pytest.param(raw_item(quantity="Infinity"), id="quantity-infinity"),
        pytest.param(raw_item(quantity="1e400"), id="quantity-1e400"),
        pytest.param(raw_item(price_cents="NaN"), id="price-nan"),
        pytest.param(raw_item(price_cents="Infinity"), id="price-infinity"),
        pytest.param(raw_item(price_cents="1e400"), id="price-1e400"),
        pytest.param(raw_item(name=r'"\ud800"'), id="name-lone-surrogate"),
    ],
)
def test_b11_hostile_body_is_422_with_detail_and_stores_nothing(
    client: TestClient, content: bytes
) -> None:
    response = add_raw(client, content)

    assert_rejected_and_nothing_stored(client, response)


def test_b12_200_adds_from_20_threads_get_ids_1_to_200() -> None:
    cart = store.CartStore()

    with ThreadPoolExecutor(max_workers=20) as pool:
        items = list(pool.map(lambda _: cart.add("Tea", 1, 300), range(200)))

    assert sorted(item.id for item in items) == list(range(1, 201))
    assert all(item == store.Item(item.id, "Tea", 1, 300) for item in items)


def test_b12_50_concurrent_posts_get_ids_1_to_50(client: TestClient) -> None:
    with ThreadPoolExecutor(max_workers=50) as pool:
        responses = list(pool.map(lambda _: add(client), range(50)))

    assert [r.status_code for r in responses] == [201] * 50
    assert sorted(r.json()["id"] for r in responses) == list(range(1, 51))


def test_b12_two_overlapping_adds_get_ids_1_and_2(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    real_item = store.Item
    # Both callers meet here, id already chosen, if add lets them overlap. If add
    # serialises them, the first waits alone until the barrier breaks.
    barrier = threading.Barrier(2, timeout=1.0)

    def meeting_item(id: int, name: str, quantity: int, price_cents: int) -> store.Item:
        with suppress(threading.BrokenBarrierError):
            barrier.wait()
        return real_item(id, name, quantity, price_cents)

    monkeypatch.setattr(store, "Item", meeting_item)
    cart = store.CartStore()

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(cart.add, "Tea", 1, 300) for _ in range(2)]
        items = [future.result() for future in futures]

    assert sorted(item.id for item in items) == [1, 2]
