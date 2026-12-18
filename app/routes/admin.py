"""Same-origin administrator endpoints."""

from flask import Blueprint, g, request

from app import auth, catalogue, prices
from app.database import db
from app.models import Listing, Product, Seller, Variant
from app.routes import price_json
from app.validation import (
    PRODUCT_FIELDS, SELLER_FIELDS, InvalidInput, body, catalogue_fields,
    identifier, path_id, text, url, variant_fields,
)

admin = Blueprint("admin", __name__)
admin.before_request(auth.check_access)
admin.get("/csrf", endpoint="csrf")(auth.csrf_token)
admin.post("/login")(auth.login)
admin.post("/logout")(auth.logout)


@admin.before_request
def reject_query():
    if request.args:
        raise InvalidInput("Administrator routes do not accept query parameters.")


@admin.post("/products")
def create_product():
    data = body(*PRODUCT_FIELDS, "variant_key", "attributes")
    product = Product(**catalogue_fields(data, product=True, create=True))
    product.variants.append(Variant(**variant_fields(data, first=True)))
    product_id = catalogue.save(product)
    return catalogue.product_detail(product_id, include_inactive=True), 201


@admin.route("/products/<product_id>", methods=["GET", "PATCH"])
def product(product_id):
    identity = path_id(product_id)
    if request.method == "PATCH":
        record = db.get_or_404(Product, identity)
        values = catalogue_fields(body(*PRODUCT_FIELDS, "is_active"), product=True, create=False)
        for key, value in values.items():
            setattr(record, key, value)
        catalogue.save(record)
    return catalogue.product_detail(identity, include_inactive=True)


@admin.post("/sellers")
def create_seller():
    values = catalogue_fields(body(*SELLER_FIELDS), product=False, create=True)
    seller = Seller(**values)
    catalogue.save(seller)
    return catalogue.seller_data(seller), 201


@admin.route("/sellers/<seller_id>", methods=["GET", "PATCH"])
def seller(seller_id):
    record = db.get_or_404(Seller, path_id(seller_id))
    if request.method == "PATCH":
        values = catalogue_fields(body(*SELLER_FIELDS, "is_active"), product=False, create=False)
        for key, value in values.items():
            setattr(record, key, value)
        catalogue.save(record)
    return catalogue.seller_data(record)


@admin.post("/products/<product_id>/variants")
def create_variant(product_id):
    product = db.get_or_404(Product, path_id(product_id))
    if not product.is_active:
        raise InvalidInput("An active product is required.")
    values = variant_fields(body("variant_key", "attributes"))
    variant = Variant(product_id=product.id, **values)
    catalogue.save(variant)
    return catalogue.variant_data(variant), 201


@admin.post("/variants/<variant_id>/listings")
def create_listing(variant_id):
    variant = db.get_or_404(Variant, path_id(variant_id))
    data = body("seller_id", "seller_sku", "canonical_url")
    seller = db.get_or_404(Seller, identifier(data.get("seller_id")))
    if not variant.product.is_active or not seller.is_active:
        raise InvalidInput("An active product and seller are required.")
    canonical = data.get("canonical_url")
    listing = Listing(
        variant_id=variant.id, seller_id=seller.id, seller_sku=text(data.get("seller_sku"), 180),
        canonical_url=url(canonical) if canonical is not None else None,
    )
    catalogue.save(listing)
    return catalogue.listing_data(listing), 201


@admin.post("/prices")
def create_price():
    data = body(
        "listing_id", "product_id", "seller_id", "variant_id", "source_id", "source_reference",
        "price", "price_paise", "mrp", "mrp_paise", "shipping", "shipping_paise", "currency",
        "price_basis", "availability", "observed_at",
    )
    return price_json(prices.record(data, g.admin), 201)


@admin.route("/prices/<observation_id>", methods=["GET", "DELETE"])
def price(observation_id):
    identity = path_id(observation_id)
    if request.method == "DELETE":
        reason = body("reason").get("reason")
        return price_json(prices.audit(identity, actor=g.admin, reason=reason))
    return price_json(prices.audit(identity))
