import requests
from flask import Flask, abort, render_template, request

import api_client
from config import load_config


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(config or load_config())

    @app.errorhandler(requests.RequestException)
    def api_unavailable(_error):
        return (
            render_template("error.html", message="השירות אינו זמין כרגע. נסו שוב בעוד רגע."),
            502,
        )

    @app.get("/")
    def index():
        return render_template("index.html", events=api_client.list_events())

    @app.route("/events/<event_id>", methods=["GET", "POST"])
    def event_page(event_id):
        event = api_client.get_event(event_id)
        if event is None:
            abort(404)
        message = error = None
        if request.method == "POST":
            payload = {"name": request.form.get("name", ""), "email": request.form.get("email", "")}
            r = api_client.register(event_id, payload)
            if r.status_code == 201:
                message = "ההרשמה הצליחה!"
            elif r.status_code == 409:
                error = "כתובת המייל הזו כבר רשומה לאירוע."
            else:
                error = "נא למלא שם וכתובת מייל תקינה."
        return render_template("event.html", event=event, message=message, error=error)

    @app.route("/admin", methods=["GET", "POST"])
    def admin():
        message = error = None
        if request.method == "POST":
            fields = ("title", "date", "location", "description")
            r = api_client.create_event({k: request.form.get(k, "") for k in fields})
            if r.status_code == 201:
                message = "האירוע נוצר."
            else:
                error = r.json().get("error", "שגיאה ביצירת האירוע.")
        events = api_client.list_events()
        for event in events:
            event["attendees"] = api_client.attendees(event["id"])
        return render_template("admin.html", events=events, message=message, error=error)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app
