"""Read environment configuration when each application is created."""

import os
from datetime import timedelta

from sqlalchemy.engine import URL, make_url
from sqlalchemy.exc import ArgumentError


def database_url(value: str) -> URL:
    """Support only the two tested backends and select psycopg 3 explicitly."""
    try:
        url = make_url(value)
    except (ArgumentError, ValueError):
        # A URL parser error can contain credentials. Do not chain it.
        raise ValueError("Invalid DATABASE_URL.") from None

    if url.drivername in {"postgres", "postgresql", "postgresql+psycopg"}:
        if not url.database:
            raise ValueError("DATABASE_URL requires a PostgreSQL database name.")
        return url.set(drivername="postgresql+psycopg")
    if url.drivername == "sqlite" and not (url.username or url.password or url.host or url.port):
        return url
    raise ValueError("DATABASE_URL must use SQLite or PostgreSQL.")


def settings() -> dict:
    environment = os.getenv("WORTHWAIT_ENV", "development")
    if environment not in {"development", "production"}:
        raise ValueError("WORTHWAIT_ENV must be development or production.")

    production = environment == "production"
    url = database_url(os.getenv("DATABASE_URL", "sqlite:///worthwait.db"))
    postgres = url.get_backend_name() == "postgresql"
    secret = os.getenv("SECRET_KEY")
    if production:
        if not postgres:
            raise ValueError("Production requires a PostgreSQL DATABASE_URL.")
        if not secret or len(secret) < 32:
            raise ValueError("Production requires a SECRET_KEY of at least 32 characters.")
        if os.getenv("FLASK_DEBUG", "0").lower() not in {"0", "false", "no", ""}:
            raise ValueError("Disable FLASK_DEBUG in production.")

    options = {"hide_parameters": True}
    if postgres:
        options.update(pool_pre_ping=True, pool_timeout=5, connect_args={"connect_timeout": 5})
    return {
        "WORTHWAIT_ENV": environment,
        "SECRET_KEY": secret,
        "DEBUG": False,
        "MAX_CONTENT_LENGTH": 32 * 1024,
        "PERMANENT_SESSION_LIFETIME": timedelta(minutes=30),
        "SESSION_REFRESH_EACH_REQUEST": False,
        "SESSION_COOKIE_NAME": "worthwait_session",
        "SESSION_COOKIE_HTTPONLY": True,
        "SESSION_COOKIE_SECURE": production,
        "SESSION_COOKIE_SAMESITE": "Lax",
        "SQLALCHEMY_DATABASE_URI": url,
        "SQLALCHEMY_ENGINE_OPTIONS": options,
    }
