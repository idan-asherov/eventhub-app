from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from flask import Blueprint, current_app, jsonify, request

bp = Blueprint("registrations", __name__)


def _find_event(event_id):
    try:
        oid = ObjectId(event_id)
    except (InvalidId, TypeError):
        return None
    return current_app.db.events.find_one({"_id": oid})


@bp.post("/events/<event_id>/register")
def register(event_id):
    event = _find_event(event_id)
    if event is None:
        return jsonify(error="event not found"), 404
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    if not name or "@" not in email:
        return jsonify(error="name and a valid email are required"), 400
    regs = current_app.db.registrations
    if regs.find_one({"event_id": event["_id"], "email": email}):
        return jsonify(error="already registered"), 409
    registered_at = datetime.now(timezone.utc).isoformat()
    regs.insert_one(
        {
            "event_id": event["_id"],
            "name": name,
            "email": email,
            "registered_at": registered_at,
        }
    )
    return jsonify(name=name, email=email, registered_at=registered_at), 201


@bp.get("/events/<event_id>/attendees")
def attendees(event_id):
    event = _find_event(event_id)
    if event is None:
        return jsonify(error="event not found"), 404
    docs = current_app.db.registrations.find({"event_id": event["_id"]}).sort("registered_at", 1)
    return jsonify(
        [
            {"name": d["name"], "email": d["email"], "registered_at": d["registered_at"]}
            for d in docs
        ]
    )
