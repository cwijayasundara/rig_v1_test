import pytest
from fastapi.testclient import TestClient

from cart.main import create_app


@pytest.fixture
def client() -> TestClient:
    """A client on a new app, so each test starts with an empty cart."""
    return TestClient(create_app())
