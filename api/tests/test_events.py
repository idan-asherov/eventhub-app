VALID = {"title": "DevOps Meetup", "date": "2027-01-20T18:00", "location": "Tel Aviv"}


def test_create_event_returns_201_and_id(client):
    r = client.post("/events", json=VALID)
    assert r.status_code == 201
    body = r.get_json()
    assert body["id"]
    assert body["title"] == "DevOps Meetup"


def test_create_event_missing_fields_returns_400(client):
    r = client.post("/events", json={"title": "x"})
    assert r.status_code == 400
    assert "date" in r.get_json()["error"]


def test_create_event_bad_date_returns_400(client):
    r = client.post("/events", json={**VALID, "date": "not-a-date"})
    assert r.status_code == 400


def test_list_events_empty(client):
    assert client.get("/events").get_json() == []


def test_list_events_sorted_by_date(client):
    client.post("/events", json={**VALID, "title": "Later", "date": "2027-03-01T10:00"})
    client.post("/events", json={**VALID, "title": "Sooner", "date": "2027-02-01T10:00"})
    r = client.get("/events")
    assert r.status_code == 200
    assert [e["title"] for e in r.get_json()] == ["Sooner", "Later"]
