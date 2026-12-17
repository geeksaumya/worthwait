"""Synthetic examples in isolated, migrated databases."""

from datetime import datetime, timedelta, timezone
from secrets import token_urlsafe

import pytest
from sqlalchemy import delete, insert, select, update
from sqlalchemy.exc import IntegrityError, StatementError
from werkzeug.security import check_password_hash

from app.database import db
from app.models import Administrator, Dataset, Listing, PriceObservation, Product, Seller, Source, Variant

OBSERVED = datetime.fromisoformat("2025-02-01T12:00:00.123456+05:30")


@pytest.fixture
def offer(catalogue):
    product = Product(name="  Demo Mug ", category=" Home ", brand="Example")
    variant = Variant(product=product, variant_key="blue-350", attributes={"capacity_ml": 350})
    listing = Listing(
        variant=variant, seller=Seller(name="Demo Seller"), seller_sku="sample-1",
        canonical_url="https://seller.example/blue",
    )
    source = Source(dataset=Dataset(kind="synthetic"), source_type="manual",
                    reference="example", reuse_status="approved")
    db.session.add_all([listing, source])
    db.session.commit()
    return listing, source


def point(offer, **changes):
    listing, source = offer
    values = dict(listing=listing, source=source, price_paise=30005, observed_at=OBSERVED)
    return PriceObservation(**(values | changes))


def test_history_round_trip_and_deactivation(offer):
    listing, source = offer
    product = listing.variant.product
    assert product.name == "Demo Mug" and product.name_key == "demo mug"
    assert product.category == "Home" and product.category_key == "home"
    assert product.updated_at >= product.created_at
    db.session.add_all([
        point(offer, observed_at=OBSERVED + timedelta(days=7), shipping_paise=0),
        point(offer, mrp_paise=45000, availability="in_stock"),
    ])
    db.session.commit()
    identity = listing.id
    product.name = "Updated Mug"
    product.is_active = listing.seller.is_active = listing.is_active = False
    db.session.commit()
    db.session.remove()
    db.engine.dispose()

    saved = db.session.get(Listing, identity)
    assert saved.variant.product.name_key == "updated mug"
    assert saved.variant.attributes == {"capacity_ml": 350}
    assert not saved.is_active and not saved.seller.is_active and not saved.variant.product.is_active
    earlier, later = saved.observations
    assert earlier.observed_at == OBSERVED.astimezone(timezone.utc)
    assert earlier.observed_at.tzinfo == timezone.utc
    assert earlier.observed_at < later.observed_at <= later.created_at
    assert earlier.source.dataset.kind == "synthetic"
    assert earlier.source.source_type == "manual"
    assert earlier.source.reference == "example"
    assert earlier.price_paise == later.price_paise == 30005
    assert earlier.currency == "INR" and earlier.price_basis == "excluding_shipping"
    assert earlier.mrp_paise == 45000 and earlier.shipping_paise is None
    assert later.mrp_paise is None and later.shipping_paise == 0
    assert earlier.availability == "in_stock" and later.availability == "unknown"


def test_listing_identity_and_duplicate_instant(offer):
    first, source = offer
    second = Listing(variant=first.variant, seller=Seller(name="Other Seller"), seller_sku="sample-1")
    db.session.add_all([point(offer), point((second, source), price_paise=35000),
                        point(offer, price_basis="including_shipping", price_paise=34000)])
    db.session.commit()
    # The same instant with a different offset is still the same observation slot.
    for price in (30005, 29000):
        db.session.add(point(offer, observed_at=OBSERVED.astimezone(timezone.utc), price_paise=price))
        with pytest.raises(IntegrityError):
            db.session.commit()
        db.session.rollback()
    assert len(first.observations) == 2
    assert second.observations[0].price_paise == 35000

    for duplicate in (
        Variant(product_id=first.variant.product_id, variant_key=first.variant.variant_key),
        Listing(variant_id=first.variant_id, seller_id=first.seller_id, seller_sku=first.seller_sku),
        Listing(variant_id=first.variant_id, seller_id=first.seller_id, seller_sku="other",
                canonical_url=first.canonical_url),
    ):
        db.session.add(duplicate)
        with pytest.raises(IntegrityError):
            db.session.commit()
        db.session.rollback()


def test_history_requires_audited_corrections(offer):
    admin = Administrator(username=" Reviewer ")
    password = token_urlsafe(24)
    admin.set_password(password)
    original = point(offer)
    db.session.add_all([admin, original])
    db.session.commit()
    assert admin.username == "reviewer"
    assert admin.password_hash != password and check_password_hash(admin.password_hash, password)

    original.price_paise = 10
    with pytest.raises(IntegrityError, match="first invalidation"):
        db.session.flush()
    db.session.rollback()
    db.session.delete(original)
    with pytest.raises(IntegrityError, match="cannot be deleted"):
        db.session.flush()
    db.session.rollback()
    with pytest.raises(ValueError):
        original.invalidate(admin, "  ")
    original.invalidate(admin, "Transposed digits")
    db.session.flush()
    db.session.add(point(offer, price_paise=30050))
    db.session.commit()
    active = db.session.scalars(select(PriceObservation).where(
        PriceObservation.invalidated_at.is_(None)
    )).one()
    assert active.price_paise == 30050
    assert original.price_paise == 30005 and original.invalidated_by == admin
    assert original.invalidated_at >= original.created_at
    original.invalidation_reason = "Different reason"
    with pytest.raises(IntegrityError, match="first invalidation"):
        db.session.flush()
    db.session.rollback()


def test_foreign_keys_restrict_deleting_referenced_records(offer):
    listing, source = offer
    db.session.add(point(offer))
    db.session.commit()
    db.session.remove()
    db.engine.dispose()
    for model in (Product, Seller, Variant, Listing, Source, Dataset):
        with pytest.raises(IntegrityError):
            db.session.execute(delete(model))
        db.session.rollback()


def test_database_checks_survive_bypassing_model_validation(offer):
    listing, source = offer
    valid = dict(listing_id=listing.id, source_id=source.id, observed_at=OBSERVED, price_paise=100)
    invalid = [
        {"listing_id": -1}, {"source_id": -1}, {"price_paise": 0}, {"price_paise": -1},
        {"shipping_paise": -1}, {"mrp_paise": -1}, {"currency": "USD"},
        {"availability": "invalid"}, {"price_basis": "unknown"},
        {"invalidation_reason": "missing actor"}, {"observed_at": OBSERVED + timedelta(days=36500)},
    ]
    if db.engine.dialect.name == "sqlite":
        invalid.extend([{"price_paise": 12.5}, {"price_paise": "invalid"}, {"mrp_paise": 3.5}])
    for change in invalid:
        with pytest.raises(IntegrityError):
            db.session.execute(insert(PriceObservation.__table__).values(**(valid | change)))
        db.session.rollback()


def test_pending_and_revoked_sources_cannot_supply_new_measurements(offer):
    _, source = offer
    for status in ("pending", "revoked"):
        source.reuse_status = status
        db.session.commit()
        db.session.add(point(offer))
        with pytest.raises(IntegrityError, match="approved source"):
            db.session.commit()
        db.session.rollback()


def test_database_keeps_datasets_separate(offer):
    incompatible = [
        Dataset(id=2, kind="real"),
        Source(dataset_kind="real", source_type="manual", reference="external"),
        Source(dataset_kind="synthetic", source_type="csv"),
        Source(dataset_kind="synthetic", source_type="scrape", reference="invalid"),
        Administrator(username="admin", password_hash="unhashed"),
    ]
    for record in incompatible:
        db.session.add(record)
        with pytest.raises(IntegrityError):
            db.session.commit()
        db.session.rollback()


def test_timezone_required(offer):
    db.session.add(point(offer, observed_at=OBSERVED.replace(tzinfo=None)))
    with pytest.raises(StatementError, match="UTC offset"):
        db.session.commit()
    db.session.rollback()


def test_price_values_and_catalogue_input_are_validated():
    for amount in (True, False, 1.5, "123", 0, -1, None, 2**63):
        with pytest.raises(ValueError, match="integer paise"):
            PriceObservation(price_paise=amount)
    with pytest.raises(ValueError):
        Seller(name="  ")
    with pytest.raises(ValueError):
        Product(name="Mug", category="")
    for url in ("http://insecure.example", "/relative", "https://bad link.example"):
        with pytest.raises(ValueError):
            Listing(canonical_url=url)


def test_bulk_writes_cannot_erase_history(offer):
    original = point(offer)
    db.session.add(original)
    db.session.commit()
    table = PriceObservation.__table__
    attempts = [delete(table), update(table).values(price_paise=1)]
    if db.engine.dialect.name == "sqlite":
        attempts.append(insert(table).prefix_with("OR REPLACE").values(
            listing_id=original.listing_id, source_id=original.source_id,
            price_paise=1, observed_at=original.observed_at,
        ))
    for statement in attempts:
        with pytest.raises(IntegrityError):
            db.session.execute(statement)
        db.session.rollback()
    assert db.session.scalars(select(PriceObservation.price_paise)).one() == 30005
