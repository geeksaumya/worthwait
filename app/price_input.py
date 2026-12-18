"""Exact INR amounts and UTC instants for observation requests."""

import re
from datetime import date, datetime, time, timezone
from decimal import Decimal

from .validation import InvalidInput

BASIS = ("excluding_shipping", "including_shipping")
AVAILABILITY = ("in_stock", "out_of_stock", "unknown")
MAX_PAISE = 2**63 - 1
TIMESTAMP = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]{1,6})?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
)


def instant(value) -> datetime:
    if not isinstance(value, str) or not TIMESTAMP.fullmatch(value):
        raise InvalidInput("Expected a date and time with seconds and a UTC offset.")
    try:
        return datetime.fromisoformat(value).astimezone(timezone.utc)
    except (ValueError, OverflowError):
        raise InvalidInput("Invalid timestamp.") from None


def date_bound(value, *, end=False):
    if value is None:
        return None
    if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        try:
            return datetime.combine(date.fromisoformat(value), time.max if end else time.min,
                                    tzinfo=timezone.utc)
        except ValueError:
            raise InvalidInput("Invalid calendar date.") from None
    return instant(value)


def amount(data: dict, field: str) -> int | None:
    """Accept one exact rupee amount or integer paise. Never round user input."""
    key = field + "_paise"
    if field in data and key in data:
        raise InvalidInput(f"Supply either {field} or {key}.")
    value = data.get(key, data.get(field))
    if value is None and field != "price":
        return None
    minimum = 1 if field == "price" else 0
    if key in data:
        if type(value) is int and minimum <= value <= MAX_PAISE:
            return value
    else:
        if isinstance(value, str) and re.fullmatch(r"[0-9]{1,17}(?:\.[0-9]{1,2})?", value):
            value = Decimal(value)
        if type(value) in (int, Decimal):
            rupees = Decimal(value)
            # Check scale and range before multiplication to avoid decimal rounding.
            if (rupees.is_finite() and -2 <= rupees.as_tuple().exponent <= 16
                    and 0 <= rupees <= Decimal(MAX_PAISE).scaleb(-2)):
                paise = int(rupees * 100)
                if paise >= minimum:
                    return paise
    raise InvalidInput(f"Invalid {field}. Use exact INR with up to two decimal places or integer paise.")


def price_basis(value):
    if value not in BASIS:
        raise InvalidInput("Choose excluding_shipping or including_shipping.")
    return value


def measurement(data, now):
    if data.get("currency") != "INR":
        raise InvalidInput("Currency must be INR.")
    availability = data.get("availability", "unknown")
    if availability not in AVAILABILITY:
        raise InvalidInput("Invalid availability.")
    observed_at = instant(data.get("observed_at"))
    if observed_at > now:
        raise InvalidInput("Observation time cannot be in the future.")
    return {
        "price_paise": amount(data, "price"), "mrp_paise": amount(data, "mrp"),
        "shipping_paise": amount(data, "shipping"), "availability": availability,
        "currency": "INR", "price_basis": price_basis(data.get("price_basis", BASIS[0])),
        "observed_at": observed_at,
    }
