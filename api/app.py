from flask import Flask, jsonify
from pymongo import MongoClient

from config import load_config
from events import bp as events_bp
from registrations import bp as registrations_bp


def create_app(config=None, db=None):
    app = Flask(__name__)
    app.config.update(config or load_config())
    if db is None:
        client = MongoClient(app.config["MONGO_URI"], serverSelectionTimeoutMS=3000)
        db = client[app.config["MONGO_DB"]]
    app.db = db
    app.register_blueprint(events_bp)
    app.register_blueprint(registrations_bp)

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    return app
