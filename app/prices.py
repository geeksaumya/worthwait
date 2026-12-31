"""One exact seller listing per series, with private correction evidence."""

from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import Conflict, Forbidden, NotFound

from .database import db
from .models import Listing, ObservationRecorder, PriceObservation, Product, Seller, Source, Variant
from .models.common import utc_now
from .price_input import measurement
from .synthetic_source import source_reference
from .validation import InvalidInput, identifier, text


class OccupiedSlot(Conflict):
    """A retry and a different measurement require different operator feedback."""

    def __init__(self, duplicate):
        self.error_code = "duplicate_observation" if duplicate else "observation_conflict"
        super().__init__("This observation already exists." if duplicate else
                         "Another observation occupies this listing, basis and time.")


def listing_identity(*, product_id=None, listing_id=None, seller_id=None, variant_id=None,
                     for_write=False):
    statement = (
        select(Variant.product_id, Listing.variant_id, Listing.seller_id, Listing.id.label("listing_id"))
        .select_from(Listing).join(Listing.variant).join(Variant.product).join(Listing.seller)
        .where(Product.is_active, Seller.is_active, Listing.is_active)
    )
    for column, value in ((Variant.product_id, product_id), (Listing.id, listing_id),
                          (Listing.seller_id, seller_id), (Listing.variant_id, variant_id)):
        if value is not None:
            statement = statement.where(column == value)
    if for_write:
        statement = statement.with_for_update(read=True)
    rows = db.session.execute(statement.limit(2)).mappings().all()
    if len(rows) > 1:
        raise InvalidInput("Multiple listings match. Choose a listing_id.")
    if rows:
        return dict(rows[0])
    if not for_write and listing_id is None and seller_id is None and variant_id is None:
        if db.session.scalar(select(Product.id).where(Product.id == product_id, Product.is_active)):
            return {"product_id": product_id, "variant_id": None, "seller_id": None, "listing_id": None}
    raise NotFound()


def manual_source(data):
    if ("source_reference" in data) == ("source_id" in data):
        raise InvalidInput("Supply exactly one source_reference or source_id.")
    statement = select(Source)
    if "source_id" in data:
        statement = statement.where(Source.id == identifier(data["source_id"]))
    else:
        reference = source_reference(data["source_reference"])
        statement = statement.where(Source.reference == reference)
    matches = db.session.scalars(statement.limit(2).with_for_update(read=True)).all()
    if not matches:
        raise NotFound()
    if len(matches) > 1:
        raise InvalidInput("Ambiguous source reference. Supply source_id.")
    source = matches[0]
    if (source.dataset_kind != "synthetic" or source.source_type != "manual"
            or source.reuse_status != "approved"):
        raise Forbidden()
    return source


def timestamp(value):
    return value.isoformat().replace("+00:00", "Z") if value is not None else None


def point_data(point, source):
    return {
        "id": point.id, "observed_at": timestamp(point.observed_at),
        "created_at": timestamp(point.created_at), "availability": point.availability,
        "price": Decimal(point.price_paise).scaleb(-2), "price_paise": point.price_paise,
        "mrp": Decimal(point.mrp_paise).scaleb(-2) if point.mrp_paise is not None else None,
        "mrp_paise": point.mrp_paise, "shipping_paise": point.shipping_paise,
        "source_type": source.source_type, "source_reference": source.reference,
    }


def record(data, actor):
    now = utc_now()
    values = measurement(data, now)
    keys = {key: identifier(data[key]) for key in
            ("listing_id", "product_id", "variant_id", "seller_id") if key in data}
    if "listing_id" not in keys and not {"product_id", "seller_id"} <= keys.keys():
        raise InvalidInput("Supply listing_id or product_id and seller_id.")
    # SQLite ignores FOR SHARE. Reserve the writer while checking active records.
    connection = db.session.connection()
    if connection.dialect.name == "sqlite" and not connection.connection.driver_connection.in_transaction:
        connection.exec_driver_sql("BEGIN IMMEDIATE")
    identity = listing_identity(**keys, for_write=True)
    source = manual_source(data)
    values.update(listing_id=identity["listing_id"], source_id=source.id)
    point = PriceObservation(**values, created_at=now)
    db.session.add(point)
    try:
        # The unique index arbitrates simultaneous writes. Compare only after rollback.
        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        occupied = db.session.scalar(select(PriceObservation).filter_by(
            listing_id=values["listing_id"], observed_at=values["observed_at"],
            currency=values["currency"], price_basis=values["price_basis"], invalidated_at=None,
        ))
        if occupied is None:
            raise
        duplicate = all(getattr(occupied, key) == value for key, value in values.items())
        raise OccupiedSlot(duplicate) from None

    db.session.add(ObservationRecorder(observation_id=point.id, admin_id=actor.id))
    response = identity | point_data(point, source) | {
        "currency": point.currency, "basis": point.price_basis, "synthetic": True,
    }
    db.session.commit()
    return response


def audit(observation_id, *, actor=None, reason=None):
    statement = (
        select(PriceObservation).join(PriceObservation.source)
        .where(PriceObservation.id == observation_id, Source.dataset_kind == "synthetic",
               Source.source_type == "manual")
    )
    if actor is not None:
        statement = statement.with_for_update()
    point = db.session.scalar(statement)
    if point is None:
        raise NotFound()
    if actor is not None:
        if point.invalidated_at is not None:
            raise Conflict()
        point.invalidate(actor, text(reason, 500))
        db.session.commit()

    recorder = db.session.get(ObservationRecorder, point.id)
    return point_data(point, point.source) | {
        "listing_id": point.listing_id, "currency": point.currency, "basis": point.price_basis,
        "synthetic": True, "source_id": point.source_id,
        "recorded_by_id": recorder.admin_id if recorder else None,
        "invalidated_at": timestamp(point.invalidated_at),
        "invalidated_by_id": point.invalidated_by_id,
        "invalidation_reason": point.invalidation_reason,
    }
