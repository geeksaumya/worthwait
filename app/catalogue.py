"""Catalogue lookups and representations. No retailer requests or price writes."""

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload
from werkzeug.exceptions import NotFound

from .database import db
from .models import Listing, Product, Seller, Variant


def seller_data(seller: Seller):
    return {
        "id": seller.id, "name": seller.name,
        "website_url": seller.website_url, "is_active": seller.is_active,
    }


def listing_data(listing: Listing):
    return {
        "id": listing.id, "variant_id": listing.variant_id, "seller_id": listing.seller_id,
        "seller": seller_data(listing.seller), "seller_sku": listing.seller_sku,
        "canonical_url": listing.canonical_url, "is_active": listing.is_active,
    }


def variant_data(variant: Variant, *, include_inactive=False):
    return {
        "id": variant.id, "product_id": variant.product_id,
        "variant_key": variant.variant_key, "attributes": variant.attributes,
        "listings": [
            listing_data(item) for item in sorted(variant.listings, key=lambda item: item.id)
            if include_inactive or (item.is_active and item.seller.is_active)
        ],
    }


def product_data(product: Product):
    return {
        "id": product.id, "name": product.name, "category": product.category,
        "brand": product.brand, "description": product.description, "image_url": product.image_url,
        "is_active": product.is_active, "created_at": product.created_at.isoformat(),
        "updated_at": product.updated_at.isoformat(),
    }


def product_detail(product_id: int, *, include_inactive=False):
    statement = select(Product).where(Product.id == product_id).options(
        selectinload(Product.variants).selectinload(Variant.listings).joinedload(Listing.seller)
    )
    if not include_inactive:
        statement = statement.where(Product.is_active)
    product = db.session.scalar(statement)
    if product is None:
        raise NotFound()
    return product_data(product) | {
        "variants": [
            variant_data(variant, include_inactive=include_inactive)
            for variant in sorted(product.variants, key=lambda variant: variant.id)
        ]
    }


def _search_key(column, generated_key, term):
    """Use the existing keys for ASCII and handle accented input even in a C locale."""
    if term.isascii():
        return generated_key
    if db.engine.dialect.name == "sqlite":
        return func.ww_lower(column)
    return func.lower(column.collate("und-x-icu"))


def products(search: str, category: str):
    statement = select(Product).where(Product.is_active)
    if search:
        # Match literal percent, underscore and escape characters in product names.
        name = _search_key(Product.name, Product.name_key, search)
        statement = statement.where(name.contains(search.lower(), autoescape=True))
    if category:
        key = _search_key(Product.category, Product.category_key, category)
        statement = statement.where(key == category.lower())
    return statement.order_by(Product.id)


def sellers():
    return select(Seller).where(Seller.is_active).order_by(Seller.id)


def resolve_listing(url: str):
    statement = (
        select(Product.id.label("product_id"), Variant.id.label("variant_id"),
               Seller.id.label("seller_id"), Listing.id.label("listing_id"))
        .select_from(Listing)
        .join(Listing.seller).join(Listing.variant).join(Variant.product)
        .where(Listing.canonical_url == url, Product.is_active, Seller.is_active, Listing.is_active)
    )
    match = db.session.execute(statement).mappings().one_or_none()
    if match is None:
        raise NotFound()
    return dict(match)


def save(record):
    db.session.add(record)
    db.session.flush()
    identity = record.id
    db.session.commit()
    return identity
