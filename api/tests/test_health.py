import pytest

from app import create_app
from config import load_config


def test_health_returns_ok():
    app = create_app({"MONGO_URI": "mongodb://x", "MONGO_DB": "test"})
    response = app.test_client().get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_missing_env_fails_fast(monkeypatch):
    monkeypatch.delenv("MONGO_URI", raising=False)
    monkeypatch.delenv("MONGO_DB", raising=False)
    with pytest.raises(RuntimeError, match="MONGO_URI"):
        load_config()
