"""WorthWait application factory."""

from pathlib import Path

from flask import Flask, redirect, request, url_for
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from werkzeug.exceptions import Conflict, HTTPException, ServiceUnavailable

from .auth import LoginAttempts, create_admin
from .config import settings
from .database import db, init_database
from .demo_source import init_demo_source
from .prices import OccupiedSlot
from .routes.admin import admin
from .routes.catalogue import public
from .routes.health import health
from .validation import InvalidInput

PREVIEW = Path(__file__).resolve().parents[1] / "docs" / "preview"


def create_app() -> Flask:
    app = Flask(__name__, static_folder=PREVIEW, static_url_path="/preview")
    app.config.from_mapping(settings())
    init_database(app)
    app.extensions["login_attempts"] = LoginAttempts()
    app.cli.add_command(create_admin)
    app.cli.add_command(init_demo_source)
    app.register_blueprint(admin, url_prefix="/api/v1/admin")
    app.register_blueprint(public, url_prefix="/api/v1")
    app.register_blueprint(health, url_prefix="/api/v1")

    @app.get("/")
    def home():
        return redirect(url_for("static", filename="index.html"))

    @app.errorhandler(HTTPException)
    def http_error(error):
        response = error.get_response()
        if request.path.startswith("/api/"):
            # Keep protocol headers such as Allow, but omit exception details.
            message = error.description if isinstance(error, (InvalidInput, OccupiedSlot)) else error.name
            code = error.error_code if isinstance(error, OccupiedSlot) else error.name.lower().replace(" ", "_")
            response.data = app.json.response({"error": {"code": code, "message": message}}).data
            response.content_type = "application/json"
        return response

    @app.errorhandler(SQLAlchemyError)
    def database_error(error):
        db.session.rollback()
        if isinstance(error, IntegrityError):
            return http_error(Conflict())
        app.logger.error("Database operation failed")
        return http_error(ServiceUnavailable())

    @app.after_request
    def response_headers(response):
        if request.path.startswith("/api/"):
            response.cache_control.no_store = True
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    return app
