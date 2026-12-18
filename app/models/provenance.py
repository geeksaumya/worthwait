"""Each catalogue database has one data designation and attributed sources."""

from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from werkzeug.security import generate_password_hash

from app.database import db
from .common import UTCDateTime, required_text, utc_now


class Dataset(db.Model):
    """A single row fixes the database to either synthetic or real sources."""

    __tablename__ = "datasets"

    id: Mapped[int] = mapped_column(primary_key=True, default=1, autoincrement=False)
    kind: Mapped[str] = mapped_column(String(12), unique=True)

    __table_args__ = (
        CheckConstraint("id = 1", name="ck_dataset_singleton"),
        CheckConstraint("kind IN ('synthetic', 'real')", name="ck_dataset_kind"),
    )


class Source(db.Model):
    __tablename__ = "sources"

    id: Mapped[int] = mapped_column(primary_key=True)
    dataset_kind: Mapped[str] = mapped_column(ForeignKey("datasets.kind", ondelete="RESTRICT"))
    source_type: Mapped[str] = mapped_column(String(16))
    reference: Mapped[str | None] = mapped_column(Text)
    reuse_status: Mapped[str] = mapped_column(String(16), default="pending")
    dataset: Mapped[Dataset] = relationship()

    __table_args__ = (
        CheckConstraint("source_type IN ('manual', 'csv', 'approved_api')", name="ck_source_type"),
        CheckConstraint("reuse_status IN ('pending', 'approved', 'revoked')", name="ck_source_status"),
        CheckConstraint(
            "(dataset_kind = 'synthetic' AND source_type = 'manual') OR "
            "(reference IS NOT NULL AND length(trim(reference)) > 0)",
            name="ck_source_reference",
        ),
    )


class Administrator(db.Model):
    """Operator-provisioned identity. No default account."""

    __tablename__ = "administrators"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(100), unique=True)
    password_hash: Mapped[str] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean(create_constraint=True), default=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now)

    __table_args__ = (
        CheckConstraint("length(trim(username)) > 0", name="ck_admin_username"),
        CheckConstraint("password_hash LIKE 'scrypt:%$%$%'", name="ck_admin_password_hash"),
    )

    @validates("username")
    def validate_username(self, key, value):
        return required_text(value).casefold()

    def set_password(self, password: str) -> None:
        if not password.strip():
            raise ValueError("Password must not be empty.")
        self.password_hash = generate_password_hash(password, method="scrypt")


class AdminSession(db.Model):
    """A fresh login replaces the previous session for this administrator."""

    __tablename__ = "admin_sessions"

    admin_id: Mapped[int] = mapped_column(
        ForeignKey("administrators.id", ondelete="CASCADE"), primary_key=True
    )
    token_digest: Mapped[str] = mapped_column(String(64))
    expires_at: Mapped[datetime] = mapped_column(UTCDateTime())
