"""Use one visibility policy for charts, statistics and seller comparisons."""

from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import contains_eager
from werkzeug.exceptions import NotFound

from .analytics import STALE_AFTER_HOURS, PriceSummary, freshness
from .database import db
from .models import Listing, PriceObservation, Product, Seller, Source, Variant
from .models.common import utc_now
from .price_input import date_bound, instant, price_basis
from .prices import listing_identity, point_data, timestamp
from .validation import InvalidInput


def recording_cutoff(query):
    now = utc_now()
    cutoff = instant(query["as_of"]) if "as_of" in query else now
    if cutoff > now:
        raise InvalidInput("The recording cutoff cannot be in the future.")
    return cutoff


def visible_prices(basis, cutoff):
    return (
        select(PriceObservation).join(PriceObservation.source)
        .where(PriceObservation.currency == "INR", PriceObservation.price_basis == basis,
               PriceObservation.invalidated_at.is_(None), PriceObservation.created_at <= cutoff,
               Source.dataset_kind == "synthetic", Source.source_type == "manual",
               Source.reuse_status == "approved")
    )


def series(product_id, selectors, query, cutoff):
    start = date_bound(query.get("from"))
    end = date_bound(query.get("to"), end=True)
    if start and end and start > end:
        raise InvalidInput("The start must precede or equal the end.")
    days = None
    if "days" in query:
        raw = query["days"]
        if start or end or not (raw.isascii() and raw.isdigit() and len(raw) <= 4
                                and 1 <= int(raw) <= 3650):
            raise InvalidInput("Use days from 1 to 3650 without from or to.")
        days = int(raw)

    basis = price_basis(query.get("basis", "excluding_shipping"))
    identity = listing_identity(product_id=product_id, **selectors)
    statement = visible_prices(basis, cutoff).where(
        PriceObservation.listing_id == identity["listing_id"]
    )
    if days:
        # Anchor trailing windows to the latest eligible measurement, even on a quiet listing.
        end = db.session.scalar(statement.with_only_columns(func.max(PriceObservation.observed_at)))
        if end is not None:
            try:
                start = end - timedelta(days=days)
            except OverflowError:
                start = datetime.min.replace(tzinfo=timezone.utc)
    if start:
        statement = statement.where(PriceObservation.observed_at >= start)
    if end:
        statement = statement.where(PriceObservation.observed_at <= end)
    statement = (
        statement.options(contains_eager(PriceObservation.source))
        .order_by(PriceObservation.observed_at, PriceObservation.id)
    )
    context = identity | {
        "currency": "INR", "basis": basis, "synthetic": True, "as_of": timestamp(cutoff),
        "window": {"from": timestamp(start), "to": timestamp(end), "days": days},
    }
    return context, statement


def history(product_id, selectors, query, page, per_page):
    context, statement = series(product_id, selectors, query, recording_cutoff(query))
    result = db.paginate(statement, page=page, per_page=per_page, max_per_page=1000, error_out=False)
    return context | {
        "page": page, "per_page": per_page, "total": result.total,
        "observations": [point_data(point, point.source) for point in result.items],
    }


def summarize(product_id, selectors, query):
    """Read a series once for pages that display both statistics and a verdict."""
    cutoff = recording_cutoff(query)
    context, statement = series(product_id, selectors, query, cutoff)
    summary = PriceSummary()
    latest = None
    for point in db.session.scalars(statement.execution_options(yield_per=256)):
        summary.add(point.price_paise, point.observed_at)
        latest = point

    coverage = {
        "observation_count": summary.count,
        "first_observed_at": timestamp(summary.first_at),
        "last_observed_at": timestamp(summary.last_at),
        "history_days": (summary.last_at.date() - summary.first_at.date()).days if latest else None,
        "largest_gap_seconds": (summary.largest_gap.total_seconds()
                                if summary.largest_gap is not None else None),
        "latest": point_data(latest, latest.source) if latest else None,
        "freshness": freshness(summary.last_at, cutoff),
        "stale_after_hours": STALE_AFTER_HOURS,
    }
    return context | coverage, summary, latest.mrp_paise if latest else None


def analyze(product_id, selectors, query, *, discount=False):
    context, summary, mrp = summarize(product_id, selectors, query)
    return context | (summary.discount(mrp) if discount else summary.statistics())


def _variant(product_id, variant_id):
    statement = (
        select(Variant.id).select_from(Product).outerjoin(Product.variants)
        .where(Product.id == product_id, Product.is_active)
    )
    if variant_id is not None:
        statement = statement.where(Variant.id == variant_id)
    matches = db.session.scalars(statement.limit(2)).all()
    if not matches:
        raise NotFound()
    if len(matches) > 1:
        raise InvalidInput("Multiple variants match. Choose a variant_id.")
    return matches[0]


def seller_snapshots(product_id, variant_id, query, page, per_page):
    cutoff = recording_cutoff(query)
    basis = price_basis(query.get("basis", "excluding_shipping"))
    variant_id = _variant(product_id, variant_id)
    offers = (
        select(Listing, Seller).join(Listing.seller)
        .where(Listing.variant_id == variant_id, Listing.is_active, Seller.is_active)
    )
    total = db.session.scalar(select(func.count()).select_from(offers.subquery()))
    # Choose the latest visible point before checking stock. Otherwise a newer
    # out-of-stock observation could be replaced by an earlier in-stock price.
    latest_id = (
        visible_prices(basis, cutoff).with_only_columns(PriceObservation.id)
        .where(PriceObservation.listing_id == Listing.id)
        .order_by(PriceObservation.observed_at.desc(), PriceObservation.id.desc())
        .limit(1).correlate(Listing).scalar_subquery()
    )
    statement = (
        offers.add_columns(PriceObservation, Source)
        .outerjoin(PriceObservation, PriceObservation.id == latest_id)
        .outerjoin(Source, Source.id == PriceObservation.source_id)
        .order_by(Seller.id, Listing.id).offset((page - 1) * per_page).limit(per_page)
    )
    items = []
    for listing, seller, point, source in db.session.execute(statement):
        state = freshness(point.observed_at if point else None, cutoff)
        items.append({
            "seller_id": seller.id, "seller_name": seller.name, "listing_id": listing.id,
            "seller_sku": listing.seller_sku,
            "latest": point_data(point, source) if point else None,
            "freshness": state,
            "eligible_for_comparison": state == "recent" and point.availability == "in_stock",
        })
    return {
        "product_id": product_id, "variant_id": variant_id,
        "as_of": timestamp(cutoff), "basis": basis, "currency": "INR", "synthetic": True,
        "stale_after_hours": STALE_AFTER_HOURS, "items": items,
        "page": page, "per_page": per_page, "total": total,
    }
