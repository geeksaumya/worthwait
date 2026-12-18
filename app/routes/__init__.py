"""HTTP blueprints for the WorthWait service."""

import simplejson
from flask import Response


def price_json(payload, status=200):
    """Preserve Decimal rupee fields as JSON numbers without converting through float."""
    return Response(simplejson.dumps(payload, use_decimal=True, allow_nan=False) + "\n",
                    status=status, mimetype="application/json")
