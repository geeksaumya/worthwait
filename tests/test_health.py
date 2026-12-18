import logging

from sqlalchemy import event, text
from sqlalchemy.exc import OperationalError

from app import create_app
from app.database import db


def test_readiness_executes_sql_and_releases_connection(connected_app):
    with connected_app.app_context():
        engine = db.engine
    statements = []

    @event.listens_for(engine, "before_cursor_execute")
    def record_sql(connection, cursor, statement, parameters, context, executemany):
        statements.append(statement)

    client = connected_app.test_client()
    for _ in range(2):
        result = client.get("/api/v1/health")
        assert result.status_code == 200
        assert result.json == {"status": "ok"}
        assert result.cache_control.no_store
        assert result.headers["X-Content-Type-Options"] == "nosniff"
        assert engine.pool.checkedout() == 0
    assert len(statements) == 2
    assert all(sql.startswith("SELECT 1") for sql in statements)


def test_bound_query_round_trip(connected_app):
    with connected_app.app_context():
        price = db.session.scalar(text("SELECT :paise"), {"paise": 15025})
        assert price == 15025


def test_database_failure_is_redacted_and_recoverable(app, monkeypatch, caplog):
    def unavailable():
        raise OperationalError("private statement", {}, RuntimeError("sensitive diagnostic"))

    client = app.test_client()
    with app.app_context(), monkeypatch.context() as patch:
        patch.setattr(db.engine, "connect", unavailable)
        with caplog.at_level(logging.WARNING):
            result = client.get("/api/v1/health")

    assert result.status_code == 503
    assert result.cache_control.no_store
    assert result.json == {"error": {"code": "service_unavailable", "message": "Service Unavailable"}}
    assert "Database readiness check failed" in caplog.text
    assert "sensitive diagnostic" not in caplog.text
    assert "private statement" not in caplog.text
    assert client.get("/api/v1/health").status_code == 200


def test_unreachable_sqlite_file_returns_503_until_available(tmp_path, monkeypatch):
    directory = tmp_path / "offline"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{directory / 'data.db'}")
    app = create_app()
    client = app.test_client()
    result = client.get("/api/v1/health")
    assert result.status_code == 503
    assert str(directory) not in result.get_data(as_text=True)
    directory.mkdir()
    assert client.get("/api/v1/health").status_code == 200
    with app.app_context():
        db.engine.dispose()


def test_api_errors_preserve_method_headers(app):
    client = app.test_client()
    result = client.post("/api/v1/health")
    assert result.status_code == 405
    assert "GET" in result.allow
    assert result.json["error"]["code"] == "method_not_allowed"
    assert result.data.endswith(b"\n")
    missing = client.get("/api/v1/absent")
    assert missing.status_code == 404
    assert missing.json["error"]["code"] == "not_found"


def test_preview_is_served_without_database_or_private_files(app, monkeypatch):
    with app.app_context():
        def unexpected_connection():
            raise AssertionError("Static preview should not access the database")

        monkeypatch.setattr(db.engine, "connect", unexpected_connection)

    client = app.test_client()
    with client.get("/", follow_redirects=True) as page:
        assert page.status_code == 200
        assert page.request.path == "/preview/index.html"
        assert b"WorthWait" in page.data
    for asset in ("style.css", "preview.js", "images/mug.webp", "mark.svg"):
        with client.get(f"/preview/{asset}") as response:
            assert response.status_code == 200
    for path in ("/.env", "/preview/.env", "/preview/../API.md", "/app/config.py"):
        assert client.get(path).status_code == 404
