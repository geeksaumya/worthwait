"""Bounded input shared by the JSON endpoints."""

import json
import re
from decimal import Decimal, InvalidOperation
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
        data = json.loads(request.get_data().decode("utf-8"), object_pairs_hook=_unique_fields,
                          parse_float=Decimal)
    except (ValueError, RecursionError, InvalidOperation):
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


def path_id(value: str) -> int:
    if not re.fullmatch(r"[0-9]{1,10}", value):
        raise InvalidInput("Expected a positive 32-bit ID.")
    return identifier(int(value))


PRODUCT_FIELDS = ("name", "category", "brand", "description", "image_url")
SELLER_FIELDS = ("name", "website_url")


def catalogue_fields(data: dict, *, product: bool, create: bool) -> dict:
    values = {}
    if create or "name" in data:
        values["name"] = text(data.get("name"), 200 if product else 180)
    if product and (create or "category" in data):
        values["category"] = text(data.get("category"), 120)
    for key, maximum in (("brand", 120), ("description", 4000)):
        if key in data:
            values[key] = None if data[key] is None else text(data[key], maximum)
    for key in ("image_url", "website_url"):
        if key in data:
            values[key] = None if data[key] is None else url(data[key])
    if "is_active" in data:
        if type(data["is_active"]) is not bool:
            raise InvalidInput("Expected a boolean for is_active.")
        values["is_active"] = data["is_active"]
    return values


def variant_fields(data: dict, *, first=False) -> dict:
    key = text(data.get("variant_key", "default" if first else None), 160)
    attributes = data.get("attributes", {})
    if not isinstance(attributes, dict) or len(attributes) > 16:
        raise InvalidInput("Expected a map of at most 16 attributes.")
    clean = {}
    for name, value in attributes.items():
        name = text(name, 64)
        if name in clean:
            raise InvalidInput("Duplicate attribute.")
        if type(value) is int and abs(value) <= 2_147_483_647:
            clean[name] = value
        else:
            clean[name] = text(value, 160)
    return {"variant_key": key, "attributes": clean}
