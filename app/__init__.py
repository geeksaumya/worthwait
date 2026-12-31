"""WorthWait application factory."""

from copy import copy
from pathlib import Path

from flask import Flask, render_template, request
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from werkzeug.exceptions import Conflict, HTTPException, NotFound, ServiceUnavailable

from .auth import LoginAttempts, create_admin
from .config import settings
from .database import db, init_database
from .fixtures import seed_fixtures
from .models import Dataset
from .prices import OccupiedSlot
from .routes.admin import admin
from .routes.catalogue import public
from .routes.health import health
from .routes.web import web
from .synthetic_source import init_test_source
from .validation import InvalidInput

PREVIEW = Path(__file__).resolve().parents[1] / "docs" / "preview"


def create_app() -> Flask:
    app = Flask(__name__, static_folder=PREVIEW, static_url_path="/preview")
    app.config.from_mapping(settings())
    init_database(app)
    app.extensions["login_attempts"] = LoginAttempts()
    app.cli.add_command(create_admin)
    app.cli.add_command(init_test_source)
    # Keep the original operator command available to existing local scripts.
    legacy_source = copy(init_test_source)
    legacy_source.hidden = True
    app.cli.add_command(legacy_source, "init-demo-source")
    app.cli.add_command(seed_fixtures)
    app.register_blueprint(web)
    app.register_blueprint(admin, url_prefix="/api/v1/admin")
    app.register_blueprint(public, url_prefix="/api/v1")
    app.register_blueprint(health, url_prefix="/api/v1")

    @app.before_request
    def isolate_examples():
        if app.config["WORTHWAIT_ENV"] != "production":
            return
        if request.endpoint == "static":
            asset = request.view_args["filename"]
            if asset not in {"style.css", "mark.svg", "images/hero.webp"}:
                raise NotFound()
        elif request.blueprint in {"web", "catalogue", "admin"} and request.endpoint != "web.static":
            dataset = db.session.get(Dataset, 1)
            if dataset and dataset.kind == "synthetic":
                raise ServiceUnavailable()

    @app.errorhandler(HTTPException)
    def http_error(error):
        response = error.get_response()
        if request.path.startswith("/api/"):
            # Keep protocol headers such as Allow, but omit exception details.
            message = error.description if isinstance(error, (InvalidInput, OccupiedSlot)) else error.name
            code = error.error_code if isinstance(error, OccupiedSlot) else error.name.lower().replace(" ", "_")
            response.data = app.json.response({"error": {"code": code, "message": message}}).data
            response.content_type = "application/json"
        elif request.blueprint == "web" and request.endpoint != "web.static":
            message = {
                400: "Check your search or filters and try again.",
                404: "This product, listing or page is unavailable.",
                503: "The catalogue is temporarily unavailable. Please try again shortly.",
            }.get(error.code, "Please return to search and try again.")
            response.data = render_template("message.html", heading=error.name, message=message)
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
