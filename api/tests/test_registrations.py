EVENT = {"title": "DevOps Meetup", "date": "2027-01-20T18:00", "location": "Tel Aviv"}
PERSON = {"name": "Dana", "email": "dana@example.com"}
MISSING_ID = "000000000000000000000000"


def _event_id(client):
    return client.post("/events", json=EVENT).get_json()["id"]


def test_register_returns_201(client):
    r = client.post(f"/events/{_event_id(client)}/register", json=PERSON)
    assert r.status_code == 201
    assert r.get_json()["email"] == "dana@example.com"


def test_register_unknown_event_returns_404(client):
    assert client.post(f"/events/{MISSING_ID}/register", json=PERSON).status_code == 404


def test_register_malformed_event_id_returns_404(client):
    assert client.post("/events/not-an-id/register", json=PERSON).status_code == 404


def test_register_missing_email_returns_400(client):
    r = client.post(f"/events/{_event_id(client)}/register", json={"name": "Dana"})
    assert r.status_code == 400


def test_register_duplicate_email_returns_409(client):
    url = f"/events/{_event_id(client)}/register"
    client.post(url, json=PERSON)
    r = client.post(url, json={"name": "Dana", "email": "DANA@example.com"})
    assert r.status_code == 409


def test_attendees_in_registration_order(client):
    event_id = _event_id(client)
    client.post(f"/events/{event_id}/register", json=PERSON)
    client.post(f"/events/{event_id}/register", json={"name": "Yossi", "email": "y@example.com"})
    r = client.get(f"/events/{event_id}/attendees")
    assert r.status_code == 200
    assert [a["name"] for a in r.get_json()] == ["Dana", "Yossi"]


def test_attendees_empty(client):
    assert client.get(f"/events/{_event_id(client)}/attendees").get_json() == []


def test_attendees_unknown_event_returns_404(client):
    assert client.get(f"/events/{MISSING_ID}/attendees").status_code == 404
