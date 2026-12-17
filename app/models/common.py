"""Shared rules for values stored by both supported database engines."""

from datetime import datetime, timezone
from urllib.parse import urlsplit

from sqlalchemy import DateTime
from sqlalchemy.types import TypeDecorator


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class UTCDateTime(TypeDecorator):
    """Accept aware instants only. SQLite returns the stored UTC value as naive."""

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if value.utcoffset() is None:
            raise ValueError("A timestamp requires an explicit UTC offset.")
        return value.astimezone(timezone.utc)

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)


def required_text(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("A nonblank value is required.")
    return value.strip()


def optional_url(value: str | None) -> str | None:
    """Validate stored URL syntax. This does not grant permission to fetch it."""
    if value is None:
        return None
    value = required_text(value)
    parts = urlsplit(value)
    if (parts.scheme != "https" or not parts.hostname or parts.username is not None
            or any(c.isspace() for c in value) or "\\" in value):
        raise ValueError("Use an absolute HTTPS URL without credentials.")
    if parts.port == 0:
        raise ValueError("Invalid URL port.")
    return value
