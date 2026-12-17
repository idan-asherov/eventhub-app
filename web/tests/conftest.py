import pytest

from app import create_app


@pytest.fixture
def client():
    return create_app({"API_URL": "http://api.test"}).test_client()
