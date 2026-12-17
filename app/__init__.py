"""WorthWait application factory."""

from pathlib import Path

from flask import Flask, redirect, request, url_for
from werkzeug.exceptions import HTTPException

from .config import settings
from .database import init_database
from .routes.health import health

PREVIEW = Path(__file__).resolve().parents[1] / "docs" / "preview"


def create_app() -> Flask:
    app = Flask(__name__, static_folder=PREVIEW, static_url_path="/preview")
    app.config.from_mapping(settings())
    init_database(app)
    app.register_blueprint(health, url_prefix="/api/v1")

    @app.get("/")
    def home():
        return redirect(url_for("static", filename="index.html"))

    @app.errorhandler(HTTPException)
    def http_error(error):
        response = error.get_response()
        if request.path.startswith("/api/"):
            # Keep protocol headers such as Allow, but omit exception details.
            response.data = app.json.dumps({
                "error": {"code": error.name.lower().replace(" ", "_"), "message": error.name}
            })
            response.content_type = "application/json"
        return response

    @app.after_request
    def response_headers(response):
        if request.path.startswith("/api/"):
            response.cache_control.no_store = True
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    return app
