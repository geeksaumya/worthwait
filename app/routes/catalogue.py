"""Read-only product and seller resources."""

from flask import Blueprint, request

from app import catalogue, prices
from app.database import db
from app.routes import price_json
from app.validation import InvalidInput, body, path_id, text, url

public = Blueprint("catalogue", __name__)


def page_number(key, default, maximum):
    value = request.args.get(key, str(default))
    if not value.isascii() or not value.isdigit() or len(value) > len(str(maximum)):
        raise InvalidInput(f"Expected {key} between 1 and {maximum}.")
    number = int(value)
    if not 1 <= number <= maximum:
        raise InvalidInput(f"Expected {key} between 1 and {maximum}.")
    return number


@public.before_request
def validate_query():
    allowed = {
        "catalogue.products": {"page", "per_page", "search", "category"},
        "catalogue.sellers": {"page", "per_page"},
        "catalogue.history": {"listing_id", "seller_id", "variant_id", "basis", "from", "to",
                              "as_of", "page", "per_page"},
    }.get(request.endpoint, set())
    if any(key not in allowed or len(values) != 1 for key, values in request.args.lists()):
        raise InvalidInput("Unknown or repeated query parameter.")


def collection(statement, serialize):
    result = db.paginate(
        statement, page=page_number("page", 1, 100000),
        per_page=page_number("per_page", 20, 100), error_out=False,
    )
    return {
        "items": [serialize(record) for record in result.items],
        "page": result.page, "per_page": result.per_page, "total": result.total,
    }


@public.get("/products")
def products():
    search = text(request.args.get("search", ""), 200, blank=True)
    category = text(request.args.get("category", ""), 120, blank=True)
    return collection(catalogue.products(search, category), catalogue.product_data)


@public.get("/products/<product_id>")
def detail(product_id):
    return catalogue.product_detail(path_id(product_id))


@public.post("/products/resolve")
def resolve():
    return catalogue.resolve_listing(url(body("url").get("url")))


@public.get("/sellers")
def sellers():
    return collection(catalogue.sellers(), catalogue.seller_data)


@public.get("/products/<product_id>/prices")
def history(product_id):
    selectors = {key: path_id(request.args[key]) for key in
                 ("listing_id", "seller_id", "variant_id") if key in request.args}
    result = prices.history(
        path_id(product_id), selectors, request.args,
        page_number("page", 1, 100000), page_number("per_page", 365, 1000),
    )
    return price_json(result)
