import mongomock
import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app(
        {"MONGO_URI": "mongodb://x", "MONGO_DB": "test"},
        db=mongomock.MongoClient()["test"],
    )
    return app.test_client()
