"""Catalogue rows and compact trends with the public series visibility rules."""

from collections import defaultdict

from sqlalchemy import func, select

from .analytics import freshness, percent, rupees
from .catalogue import products
from .database import db
from .models import Listing, PriceObservation as Price, Product, Seller, Variant
from .models.common import utc_now
from .price_reads import visible_prices

PAGE_SIZE = 12


def categories():
    return db.session.scalars(
        select(func.min(Product.category)).where(Product.is_active)
        .group_by(Product.category_key).order_by(Product.category_key)
    ).all()


def trends(ids, cutoff):
    """Get the last twelve actual readings together, never a query per card."""
    result = defaultdict(list)
    if not ids:
        return result
    recent = (
        visible_prices("excluding_shipping", cutoff).where(Price.listing_id.in_(ids))
        .with_only_columns(
            Price.listing_id, Price.price_paise, Price.observed_at,
            func.row_number().over(partition_by=Price.listing_id,
                                   order_by=Price.observed_at.desc()).label("position"),
        ).subquery()
    )
    for row in db.session.execute(select(recent).where(recent.c.position <= 12)
                                  .order_by(recent.c.observed_at)):
        result[row.listing_id].append(row)
    return result


def sparkline(points):
    if len(points) < 2:
        return ""
    low = min(p.price_paise for p in points)
    spread = max(p.price_paise for p in points) - low
    span = points[-1].observed_at - points[0].observed_at
    coordinates = []
    for point in points:
        x = 100 * ((point.observed_at - points[0].observed_at) / span)
        y = 100 - 100 * (point.price_paise - low) / spread if spread else 50
        coordinates.append(f"{x:.2f},{y:.2f}")
    return " ".join(coordinates)


def browse(search, category, order, page):
    cutoff = utc_now()
    # Choose one latest active offer for each product, including ties across sellers.
    latest = (
        visible_prices("excluding_shipping", cutoff)
        .join(Price.listing).join(Listing.seller).join(Listing.variant)
        .where(Seller.is_active, Listing.is_active)
        .with_only_columns(
            Variant.product_id, Price.listing_id, Seller.name.label("seller"),
            Price.observed_at, Price.availability,
            func.row_number().over(
                partition_by=Variant.product_id, order_by=(Price.observed_at.desc(), Listing.id)
            ).label("position"),
            func.count().over(partition_by=Price.listing_id).label("readings"),
        ).subquery()
    )
    query = (
        products(search, category).order_by(None)
        .outerjoin(latest, (latest.c.product_id == Product.id) & (latest.c.position == 1))
        .add_columns(latest)
    )
    if order == "added":
        query = query.order_by(Product.created_at.desc(), Product.id.desc())
    else:
        query = query.order_by(latest.c.observed_at.desc().nulls_last(), Product.id)
    rows = db.session.execute(query.offset((page - 1) * PAGE_SIZE).limit(PAGE_SIZE + 1)).all()
    points = trends([row.listing_id for row in rows[:PAGE_SIZE] if row.listing_id], cutoff)
    cards = []
    for row in rows[:PAGE_SIZE]:
        series = points[row.listing_id]
        change = None
        if len(series) > 1:
            previous = series[-2].price_paise
            change = percent(series[-1].price_paise - previous, previous)
        cards.append({
            "product": row.Product, "seller": row.seller, "listing_id": row.listing_id,
            "observed": row.observed_at, "freshness": freshness(row.observed_at, cutoff),
            "readings": row.readings, "spark": sparkline(series), "change": change,
            "price": rupees(series[-1].price_paise) if series else None,
        })
    return cards, len(rows) > PAGE_SIZE
