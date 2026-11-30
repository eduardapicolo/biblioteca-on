import pytest
from fastapi.testclient import TestClient

from biblioteca.api.app import criar_app
from biblioteca.api.container import montar_container


@pytest.fixture
def cliente() -> TestClient:
    return TestClient(criar_app(montar_container(":memory:", "email")))
