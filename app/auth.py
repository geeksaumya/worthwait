"""Administrator provisioning, session verification and login attempt limits."""

from collections import deque
from hashlib import sha256
from hmac import compare_digest
from secrets import token_urlsafe
from threading import Lock
from time import monotonic

import click
from flask import abort, current_app, g, request, session
from flask.cli import with_appcontext
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import TooManyRequests
from werkzeug.security import check_password_hash, generate_password_hash

from .database import db
from .models import Administrator, AdminSession
from .models.common import utc_now
from .validation import InvalidInput, body, text


class LoginAttempts:
    """One minute of attempts per Flask process. Shared limits belong at deployment."""

    def __init__(self):
        self.attempts = deque()
        self.lock = Lock()

    def record(self, address):
        with self.lock:
            now = monotonic()
            while self.attempts and self.attempts[0][0] <= now - 60:
                self.attempts.popleft()
            if len(self.attempts) >= 60 or sum(ip == address for _, ip in self.attempts) >= 5:
                raise TooManyRequests(retry_after=60)
            self.attempts.append((now, address))


def username(value):
    return text(text(value, 100).casefold(), 100)


@click.command("create-admin")
@click.argument("name")
@with_appcontext
def create_admin(name):
    """Provision an administrator in a migrated database."""
    try:
        admin = Administrator(username=username(name))
    except InvalidInput:
        raise click.ClickException("Choose a printable username of 1–100 characters.") from None
    password = click.prompt("Password", hide_input=True, confirmation_prompt=True)
    if not 15 <= len(password) <= 256 or not password.strip():
        raise click.ClickException("Choose a nonblank password of 15–256 characters.")
    admin.set_password(password)
    db.session.add(admin)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise click.ClickException("That administrator already exists.") from None
    click.echo("Administrator created.")


def csrf_token():
    if "csrf" not in session:
        session["csrf"] = token_urlsafe(32)
    return {"csrf_token": session["csrf"]}


def check_access():
    """Protect the entire admin blueprint, including future management routes."""
    if request.method == "OPTIONS":
        return
    protected = request.endpoint not in {"admin.csrf", "admin.login"}
    if protected and ("admin_id" not in session or "token" not in session):
        abort(401)
    if len(current_app.secret_key or "") < 32:
        abort(503)
    if protected:
        digest = sha256(session["token"].encode()).hexdigest()
        admin = db.session.scalar(
            select(Administrator).join(AdminSession).where(
                AdminSession.admin_id == session["admin_id"],
                AdminSession.token_digest == digest,
                AdminSession.expires_at > utc_now(),
            )
        )
        if not admin or not admin.is_active:
            session.clear()
            abort(403 if admin else 401)
        g.admin = admin
        g.session_digest = digest

    if request.method not in {"GET", "HEAD"}:
        supplied = request.headers.get("X-CSRF-Token", "")
        if not supplied or not compare_digest(session.get("csrf", "").encode(), supplied.encode()):
            abort(403)


def login():
    current_app.extensions["login_attempts"].record(request.remote_addr)
    data = body("username", "password")
    name = username(data.get("username"))
    password = data.get("password")
    if (not isinstance(password, str) or not 1 <= len(password) <= 256
            or any(0xD800 <= ord(char) <= 0xDFFF for char in password)):
        raise InvalidInput("Expected a password of up to 256 characters.")
    admin = db.session.scalar(select(Administrator).where(Administrator.username == name))
    if not admin:
        # Spend the same scrypt work on an unknown username.
        generate_password_hash(password, method="scrypt")
        abort(401)
    if not check_password_hash(admin.password_hash, password) or not admin.is_active:
        abort(401)

    token = token_urlsafe(32)
    admin_id = admin.id
    db.session.merge(AdminSession(
        admin_id=admin_id, token_digest=sha256(token.encode()).hexdigest(),
        expires_at=utc_now() + current_app.permanent_session_lifetime,
    ))
    db.session.commit()
    session.clear()
    session.permanent = True
    session.update(admin_id=admin_id, token=token)
    return csrf_token()


def logout():
    # A delayed logout must never revoke a newer login.
    db.session.execute(delete(AdminSession).where(
        AdminSession.admin_id == g.admin.id, AdminSession.token_digest == g.session_digest
    ))
    db.session.commit()
    session.clear()
    return {"status": "signed_out"}
