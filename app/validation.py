"""Bounded input shared by the JSON endpoints."""

import json
import re
from urllib.parse import urlsplit

from flask import request
from werkzeug.exceptions import BadRequest

from .models.common import optional_url


class InvalidInput(BadRequest):
    """Only fixed, developer-supplied messages may be returned to callers."""


def _unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InvalidInput("Duplicate JSON field.")
        result[key] = value
    return result


def body(*allowed: str) -> dict:
    if not request.is_json:
        raise InvalidInput("Expected a JSON body.")
    try:
        data = json.loads(request.get_data().decode("utf-8"), object_pairs_hook=_unique_fields)
    except (ValueError, RecursionError):
        raise InvalidInput("Malformed JSON.") from None
    if not isinstance(data, dict) or not data or data.keys() - set(allowed):
        raise InvalidInput("Expected a nonempty object containing only supported fields.")
    return data


def text(value, limit: int, *, blank=False) -> str:
    if not isinstance(value, str):
        raise InvalidInput("Expected a string.")
    value = value.strip()
    if (not value and not blank) or len(value) > limit or not value.isprintable():
        raise InvalidInput(f"Expected printable text up to {limit} characters.")
    return value


def identifier(value) -> int:
    if type(value) is not int or not 1 <= value <= 2_147_483_647:
        raise InvalidInput("Expected a positive 32-bit ID.")
    return value


def url(value) -> str:
    """Accept public-style DNS names as identifiers. Never connect or resolve DNS."""
    value = text(value, 2048)
    try:
        optional_url(value)
        parts = urlsplit(value)
        host = parts.hostname
        labels = host.split(".")
        if (len(host) > 253 or len(labels) < 2 or not re.fullmatch("[a-z]{2,63}", labels[-1])
                or labels[-1] in {"localhost", "local", "internal"}
                or not all(re.fullmatch("[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
                           for label in labels)
                or parts.netloc.endswith(":") or "#" in value):
            raise ValueError
    except ValueError:
        raise InvalidInput("Expected an HTTPS URL with a domain and no credentials or fragment.") from None
    return value
