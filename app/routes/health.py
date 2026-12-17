"""A read-only database readiness check independent of catalogue tables."""

from flask import Blueprint, current_app
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import ServiceUnavailable

from app.database import db

health = Blueprint("health", __name__)


@health.get("/health")
def check_health():
    try:
        with db.engine.connect() as connection:
            connection.execute(select(1)).scalar_one()
    except (SQLAlchemyError, OSError):
        # Driver exceptions can include connection details.
        current_app.logger.warning("Database readiness check failed")
        raise ServiceUnavailable() from None
    return {"status": "ok"}
