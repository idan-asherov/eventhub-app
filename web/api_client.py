import requests
from flask import current_app

TIMEOUT = 5


def _url(path):
    return current_app.config["API_URL"].rstrip("/") + path


def list_events():
    r = requests.get(_url("/events"), timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()


def get_event(event_id):
    return next((e for e in list_events() if e["id"] == event_id), None)


def create_event(payload):
    return requests.post(_url("/events"), json=payload, timeout=TIMEOUT)


def register(event_id, payload):
    return requests.post(_url(f"/events/{event_id}/register"), json=payload, timeout=TIMEOUT)


def attendees(event_id):
    r = requests.get(_url(f"/events/{event_id}/attendees"), timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()
