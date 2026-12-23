import requests

import api_client

EVENT = {
    "id": "1",
    "title": "Meetup",
    "date": "2027-01-20T18:00",
    "location": "TLV",
    "description": "",
}
FORM = {"name": "Dana", "email": "d@example.com"}


class FakeResp:
    def __init__(self, status, body=None):
        self.status_code = status
        self._body = body or {}

    def json(self):
        return self._body


def test_index_lists_events(client, monkeypatch):
    monkeypatch.setattr(api_client, "list_events", lambda: [EVENT])
    r = client.get("/")
    assert r.status_code == 200
    assert "Meetup" in r.get_data(as_text=True)


def test_unknown_event_returns_404(client, monkeypatch):
    monkeypatch.setattr(api_client, "list_events", lambda: [])
    assert client.get("/events/zzz").status_code == 404


def test_register_success_shows_message(client, monkeypatch):
    monkeypatch.setattr(api_client, "list_events", lambda: [EVENT])
    monkeypatch.setattr(api_client, "register", lambda event_id, payload: FakeResp(201))
    r = client.post("/events/1", data=FORM)
    assert "ההרשמה הצליחה" in r.get_data(as_text=True)


def test_register_duplicate_shows_error(client, monkeypatch):
    monkeypatch.setattr(api_client, "list_events", lambda: [EVENT])
    monkeypatch.setattr(api_client, "register", lambda event_id, payload: FakeResp(409))
    r = client.post("/events/1", data=FORM)
    assert "כבר רשומה" in r.get_data(as_text=True)


def test_api_down_returns_502(client, monkeypatch):
    def boom():
        raise requests.ConnectionError()

    monkeypatch.setattr(api_client, "list_events", boom)
    assert client.get("/").status_code == 502


def test_admin_shows_attendees(client, monkeypatch):
    monkeypatch.setattr(api_client, "list_events", lambda: [dict(EVENT)])
    fake_attendees = [{"name": "Dana", "email": "d@example.com"}]
    monkeypatch.setattr(api_client, "attendees", lambda event_id: fake_attendees)
    r = client.get("/admin")
    assert r.status_code == 200
    assert "d@example.com" in r.get_data(as_text=True)


def test_health_does_not_need_api(client):
    assert client.get("/health").get_json() == {"status": "ok"}
