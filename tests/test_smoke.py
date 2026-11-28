from fastapi.testclient import TestClient

from cart.main import app


def test_app_serves_its_openapi_document() -> None:
    response = TestClient(app).get("/openapi.json")

    assert response.status_code == 200
    assert response.json()["info"]["title"] == "Simple Shopping Cart API"
