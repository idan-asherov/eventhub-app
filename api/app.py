from flask import Flask, jsonify

from config import load_config


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(config or load_config())

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    return app
