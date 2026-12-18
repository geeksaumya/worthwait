"""Verify actual signed cookies and the database session together."""

from datetime import timedelta
from hashlib import sha256
from secrets import token_urlsafe

from sqlalchemy import select
from werkzeug.security import check_password_hash

from app.database import db
from app.models import Administrator, AdminSession
from app.models.common import utc_now

ADMIN = "/api/v1/admin"


def test_admin_routes_require_a_key(app):
    for key in (None, "short"):
        app.config["SECRET_KEY"] = key
        result = app.test_client().get(ADMIN + "/csrf")
        assert result.status_code == 503
        assert not result.headers.get("Set-Cookie")
        assert app.test_client().post(ADMIN + "/products").status_code == 401


def test_operator_provisioning(catalogue, credentials):
    admin = db.session.scalar(select(Administrator))
    assert admin.username == "operator"
    password = credentials["password"]
    assert password not in admin.password_hash
    assert check_password_hash(admin.password_hash, password)
    runner = catalogue.test_cli_runner()
    for name, value in (("OPERATOR", token_urlsafe(24)), ("other", "short")):
        result = runner.invoke(args=["create-admin", name], input=f"{value}\n{value}\n")
        assert result.exit_code == 1
        assert value not in result.output
    db.session.remove()
    assert db.session.scalars(select(Administrator.username)).all() == ["operator"]


def test_credentials_csrf_and_logout(catalogue, credentials):
    client = catalogue.test_client()
    login = ADMIN + "/login"
    logout = ADMIN + "/logout"
    csrf = client.get(ADMIN + "/csrf")
    assert csrf.cache_control.no_store
    assert "HttpOnly" in csrf.headers["Set-Cookie"]
    assert "SameSite=Lax" in csrf.headers["Set-Cookie"]
    initial = {"X-CSRF-Token": csrf.json["csrf_token"]}
    assert client.post(login, json=credentials).status_code == 403
    assert client.post(logout, headers=initial).status_code == 401
    assert catalogue.test_client().post(login, headers=initial, json=credentials).status_code == 403
    for bad in ({"username": "absent"}, {"password": token_urlsafe()}):
        result = client.post(login, json=credentials | bad, headers=initial)
        assert result.status_code == 401
        assert result.json == {"error": {"code": "unauthorized", "message": "Unauthorized"}}

    result = client.post(login, headers=initial, json=credentials)
    assert result.status_code == 200
    assert credentials["password"] not in result.text
    rotated = {"X-CSRF-Token": result.json["csrf_token"]}
    assert rotated != initial
    assert client.post(logout, headers=initial).status_code == 403
    with client.session_transaction() as session:
        saved = db.session.get(AdminSession, session["admin_id"])
        assert saved.token_digest == sha256(session["token"].encode()).hexdigest()
        assert utc_now() < saved.expires_at <= utc_now() + timedelta(minutes=30)

    name = catalogue.config["SESSION_COOKIE_NAME"]
    cookie = client.get_cookie(name).value
    assert client.post(logout, headers=rotated).status_code == 200
    assert client.get_cookie(name) is None
    assert db.session.scalar(select(AdminSession)) is None
    client.set_cookie(name, cookie)
    assert client.post(logout, headers=rotated).status_code == 401


def test_login_replacement_expiry_and_deactivation(catalogue, credentials, signed_in):
    old, old_headers = signed_in
    client = catalogue.test_client()

    def login():
        token = client.get(ADMIN + "/csrf").json["csrf_token"]
        return client.post(ADMIN + "/login", headers={"X-CSRF-Token": token}, json=credentials)

    headers = {"X-CSRF-Token": login().json["csrf_token"]}
    assert old.post(ADMIN + "/logout", headers=old_headers).status_code == 401
    current = db.session.scalar(select(AdminSession))
    current.expires_at = utc_now() - timedelta(seconds=1)
    db.session.commit()
    assert client.post(ADMIN + "/logout", headers=headers).status_code == 401

    headers = {"X-CSRF-Token": login().json["csrf_token"]}
    admin = db.session.scalar(select(Administrator))
    admin.is_active = False
    db.session.commit()
    assert client.post(ADMIN + "/logout", headers=headers).status_code == 403
    assert login().status_code == 401


def test_attempt_limits_ignore_forwarded_headers(catalogue, credentials, monkeypatch):
    clock = 100
    monkeypatch.setattr("app.auth.monotonic", lambda: clock)
    catalogue.config["SESSION_COOKIE_SECURE"] = True
    client = catalogue.test_client()
    base = "https://localhost"
    response = client.get(ADMIN + "/csrf", base_url=base)
    assert "Secure" in response.headers["Set-Cookie"]
    token = response.json["csrf_token"]
    for i in range(6):
        result = client.post(
            ADMIN + "/login", json={}, base_url=base,
            headers={"X-CSRF-Token": token, "X-Forwarded-For": f"192.0.2.{i}"},
        )
        assert result.status_code == (400 if i < 5 else 429)
    assert result.headers["Retry-After"] == "60"
    clock += 60
    result = client.post(ADMIN + "/login", headers={"X-CSRF-Token": token},
                         json=credentials, base_url=base)
    assert result.status_code == 200
    assert "Secure" in result.headers["Set-Cookie"]
