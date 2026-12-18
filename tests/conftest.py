"""Keep tests independent of a developer's database and environment."""

import os
from uuid import uuid4

import pytest
from flask_migrate import upgrade
from sqlalchemy import text
from sqlalchemy.schema import CreateSchema, DropSchema

from app import create_app
from app.database import db


@pytest.fixture(autouse=True)
def local_settings(monkeypatch, tmp_path):
    monkeypatch.setenv("WORTHWAIT_ENV", "development")
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    monkeypatch.delenv("SECRET_KEY", raising=False)
    monkeypatch.delenv("FLASK_DEBUG", raising=False)


@pytest.fixture
def app():
    application = create_app()
    application.testing = True
    yield application
    with application.app_context():
        db.engine.dispose()


@pytest.fixture(params=["sqlite", "postgresql"])
def connected_app(request, monkeypatch):
    if request.param == "postgresql":
        url = os.getenv("TEST_POSTGRES_URL")
        if not url:
            pytest.skip("Set TEST_POSTGRES_URL to run PostgreSQL integration tests")
        monkeypatch.setenv("DATABASE_URL", url)

    application = create_app()
    application.testing = True
    with application.app_context():
        # Refuse to count an accidental SQLite fallback as a PostgreSQL pass.
        assert db.engine.dialect.name == request.param
    yield application
    with application.app_context():
        db.engine.dispose()


@pytest.fixture
def migration_app(connected_app, monkeypatch):
    """Run DDL only inside a fresh SQLite file or a unique PostgreSQL schema."""
    with connected_app.app_context():
        engine = db.engine

    if engine.dialect.name == "sqlite":
        with connected_app.app_context():
            yield connected_app
        return

    schema = "test_" + uuid4().hex
    with engine.begin() as connection:
        connection.execute(CreateSchema(schema))
    try:
        url = engine.url.update_query_dict({"options": f"-csearch_path={schema}"})
        monkeypatch.setenv("DATABASE_URL", url.render_as_string(hide_password=False))
        application = create_app()
        application.testing = True
        with application.app_context():
            with db.engine.connect() as connection:
                assert connection.scalar(text("SELECT current_schema()")) == schema
            try:
                yield application
            finally:
                db.session.remove()
                db.engine.dispose()
    finally:
        with engine.begin() as connection:
            connection.execute(DropSchema(schema, cascade=True))


@pytest.fixture
def catalogue(migration_app):
    upgrade()
    return migration_app


@pytest.fixture
def credentials(catalogue):
    """Provision an operator exactly as on a new local installation."""
    from secrets import token_urlsafe

    catalogue.config["SECRET_KEY"] = token_urlsafe(32)
    password = token_urlsafe(24)
    result = catalogue.test_cli_runner().invoke(
        args=["create-admin", "Operator"], input=f"{password}\n{password}\n"
    )
    assert result.exit_code == 0, result.output
    assert password not in result.output
    return {"username": " OPERATOR ", "password": password}


@pytest.fixture
def signed_in(catalogue, credentials):
    client = catalogue.test_client()
    csrf = client.get("/api/v1/admin/csrf").json["csrf_token"]
    result = client.post("/api/v1/admin/login", json=credentials, headers={"X-CSRF-Token": csrf})
    assert result.status_code == 200
    return client, {"X-CSRF-Token": result.json["csrf_token"]}
