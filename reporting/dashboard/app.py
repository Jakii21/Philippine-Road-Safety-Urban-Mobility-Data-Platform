"""Flask application entry point for the Phase F reporting dashboard."""

from __future__ import annotations

from flask import Flask, render_template

from .api import api_bp
from .config import Settings


def create_app(settings: Settings | None = None) -> Flask:
    app = Flask(__name__)
    app.config["SETTINGS"] = settings if settings is not None else Settings.from_env()
    app.register_blueprint(api_bp)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/favicon.ico")
    def favicon():
        return "", 204

    return app
