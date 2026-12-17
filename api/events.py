from datetime import datetime

from flask import Blueprint, current_app, jsonify, request

bp = Blueprint("events", __name__)


def _serialize(doc):
    return {
        "id": str(doc["_id"]),
        "title": doc["title"],
        "date": doc["date"],
        "location": doc["location"],
        "description": doc.get("description", ""),
    }


@bp.post("/events")
def create_event():
    data = request.get_json(silent=True) or {}
    required = ("title", "date", "location")
    missing = [f for f in required if not str(data.get(f, "")).strip()]
    if missing:
        return jsonify(error="missing fields: " + ", ".join(missing)), 400
    try:
        datetime.fromisoformat(str(data["date"]))
    except ValueError:
        return jsonify(error="date must be ISO 8601, e.g. 2027-01-20T18:00"), 400
    doc = {
        "title": str(data["title"]).strip(),
        "date": str(data["date"]),
        "location": str(data["location"]).strip(),
        "description": str(data.get("description", "")).strip(),
    }
    doc["_id"] = current_app.db.events.insert_one(doc).inserted_id
    return jsonify(_serialize(doc)), 201


@bp.get("/events")
def list_events():
    docs = current_app.db.events.find().sort("date", 1)
    return jsonify([_serialize(d) for d in docs])
