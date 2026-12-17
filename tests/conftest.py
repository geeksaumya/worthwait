"""Keep tests independent of a developer's database and environment."""

import os

import pytest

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
