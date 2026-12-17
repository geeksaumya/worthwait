from pathlib import Path

import pytest

from app import create_app
from app.config import database_url
from app.database import db


def test_development_defaults(monkeypatch):
    monkeypatch.delenv("DATABASE_URL")
    monkeypatch.delenv("WORTHWAIT_ENV")
    app = create_app()
    assert not app.debug
    with app.app_context():
        assert Path(db.engine.url.database) == Path(app.instance_path) / "worthwait.db"
        db.engine.dispose()


def test_factories_do_not_share_configuration(app, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    second = create_app()
    with second.app_context():
        assert db.engine.url.database == ":memory:"
        db.engine.dispose()
    with app.app_context():
        assert Path(db.engine.url.database).name == "test.db"


@pytest.mark.parametrize("scheme", ["postgres", "postgresql", "postgresql+psycopg"])
def test_postgres_aliases_preserve_options(scheme):
    url = database_url(f"{scheme}://db.example:5432/price?sslmode=require")
    assert url.drivername == "postgresql+psycopg"
    assert url.database == "price"
    assert url.host == "db.example"
    assert url.query["sslmode"] == "require"


@pytest.mark.parametrize("invalid", ["", "invalid", "mysql://db.example/price",
                                     "postgresql://db.example", "sqlite://host/example"])
def test_malformed_or_unsupported_urls_are_rejected(monkeypatch, invalid):
    monkeypatch.setenv("DATABASE_URL", invalid)
    with pytest.raises(ValueError, match="DATABASE_URL"):
        create_app()


def test_parser_errors_do_not_repeat_connection_details():
    with pytest.raises(ValueError) as error:
        database_url("postgresql://db.example:private-diagnostic/price")
    assert "private-diagnostic" not in str(error.value)
    assert error.value.__suppress_context__


def test_invalid_environment_does_not_fall_back_to_development(monkeypatch):
    monkeypatch.setenv("WORTHWAIT_ENV", "prodution")
    with pytest.raises(ValueError, match="WORTHWAIT_ENV"):
        create_app()


def test_production_requires_postgresql_key_and_debug_off(monkeypatch):
    monkeypatch.setenv("WORTHWAIT_ENV", "production")
    with pytest.raises(ValueError, match="PostgreSQL"):
        create_app()
    monkeypatch.setenv("DATABASE_URL", "postgresql://db.example/price")
    for invalid in ("", "short"):
        monkeypatch.setenv("SECRET_KEY", invalid)
        with pytest.raises(ValueError, match="SECRET_KEY"):
            create_app()
    monkeypatch.setenv("SECRET_KEY", "x" * 32)
    monkeypatch.setenv("FLASK_DEBUG", "1")
    with pytest.raises(ValueError, match="FLASK_DEBUG"):
        create_app()
    monkeypatch.setenv("FLASK_DEBUG", "0")
    app = create_app()
    assert not app.debug
    assert app.config["SESSION_COOKIE_SECURE"]
    with app.app_context():
        assert db.engine.dialect.driver == "psycopg"
        assert db.engine.hide_parameters
        db.engine.dispose()
