"""Fictional observations against the migrated HTTP service on both engines."""

import json
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from threading import Barrier

import pytest
from sqlalchemy import delete, event, func, select, update
from sqlalchemy.exc import IntegrityError, OperationalError

from app.database import db
from app.models import (
    Administrator, Dataset, Listing, ObservationRecorder, PriceObservation, Product, Seller, Source,
    Variant,
)

ADMIN = "/api/v1/admin"
PRICES = ADMIN + "/prices"
OBSERVED = "2025-01-01T00:00:00Z"
SOURCE = "demo-manual"


def provision(app, reference=SOURCE):
    return app.test_cli_runner().invoke(args=["init-demo-source", reference])


@pytest.fixture
def series(catalogue, signed_in):
    """Build catalogue identities using the same routes an operator uses."""
    client, headers = signed_in
    assert provision(catalogue).exit_code == 0

    def create(path, data):
        result = client.post(ADMIN + path, headers=headers, json=data)
        assert result.status_code == 201, result.text
        return result.json

    product = create("/products", {"name": "Fictional mug", "category": "Home"})
    variant = product["variants"][0]["id"]
    seller = create("/sellers", {"name": "Demo store"})
    listing = create(f"/variants/{variant}/listings", {"seller_id": seller["id"], "seller_sku": "B"})
    record = {"listing_id": listing["id"], "currency": "INR", "price": "319.05",
              "source_reference": SOURCE, "observed_at": OBSERVED}
    history = f"/api/v1/products/{product['id']}/prices"
    return record, history


def submit(signed_in, data):
    client, headers = signed_in
    return client.post(PRICES, headers=headers, json=data)


def test_explicit_source_setup_and_denied_reapproval(catalogue):
    assert provision(catalogue, "https://shop.example/path").exit_code == 1
    assert db.session.get(Dataset, 1) is None
    for _ in range(2):
        assert provision(catalogue).exit_code == 0
    assert db.session.scalar(select(func.count()).select_from(Source)) == 1
    assert db.session.scalar(select(PriceObservation)) is None
    source = db.session.scalar(select(Source))
    assert source.dataset_kind == "synthetic" and source.reference == SOURCE
    for status in ("pending", "revoked"):
        source.reuse_status = status
        db.session.commit()
        assert provision(catalogue).exit_code == 1
        db.session.refresh(source)
        assert source.reuse_status == status


def test_source_command_and_writes_refuse_real_store(catalogue, signed_in):
    # Test the permission boundary with empty metadata, without any real price history.
    db.session.add(Dataset(kind="real"))
    db.session.commit()
    assert provision(catalogue).exit_code == 1
    assert db.session.scalar(select(Source)) is None
    assert db.session.get(Dataset, 1).kind == "real"
    source = Source(dataset_kind="real", reference="restricted", source_type="manual",
                    reuse_status="approved")
    listing = Listing(
        variant=Variant(product=Product(name="Example", category="Home"), variant_key="one"),
        seller=Seller(name="Example shop"), seller_sku="X",
    )
    db.session.add_all([source, listing])
    db.session.commit()
    rejected = submit(signed_in, {"listing_id": listing.id, "price_paise": 1, "currency": "INR",
                                  "observed_at": OBSERVED, "source_id": source.id})
    assert rejected.status_code == 403
    assert db.session.scalar(select(PriceObservation)) is None


def test_record_history_and_exact_wire_amounts(catalogue, series, signed_in):
    data, path = series
    public = catalogue.test_client()
    assert public.get(path).json["observations"] == []
    record = data | {"mrp": "350.00", "shipping_paise": 0, "availability": "in_stock",
                     "observed_at": "2025-01-01T05:30:00.000001+05:30"}
    result = submit(signed_in, record)
    assert result.status_code == 201
    point = result.json
    assert point["synthetic"] and point["source_reference"] == SOURCE
    assert point["price_paise"] == 31905 and point["mrp_paise"] == 35000
    assert point["observed_at"] == "2025-01-01T00:00:00.000001Z"
    assert point["created_at"].endswith("Z") and point["created_at"] > point["observed_at"]
    assert point["shipping_paise"] == 0 and point["availability"] == "in_stock"

    # Preserve the last paise even beyond the precision of binary floating-point.
    large = data | {"price": "92233720368547758.07", "mrp": 0}
    raw = json.dumps(large).replace('"92233720368547758.07"', "92233720368547758.07")
    client, headers = signed_in
    result = client.post(PRICES, data=raw, content_type="application/json", headers=headers)
    assert result.status_code == 201
    db.session.remove()
    result = public.get(path, query_string={"seller_id": point["seller_id"]})
    assert result.status_code == 200 and result.cache_control.no_store
    body = json.loads(result.data, parse_float=Decimal)
    for key in ("listing_id", "seller_id", "product_id", "variant_id"):
        assert body[key] == point[key]
    assert body["synthetic"] and body["currency"] == "INR" and body["basis"] == "excluding_shipping"
    first, second = body["observations"]
    assert first["observed_at"] == OBSERVED and second["id"] == point["id"]
    assert first["price"] == Decimal("92233720368547758.07") and first["price_paise"] == 2**63 - 1
    assert first["mrp"] == 0 and first["shipping_paise"] is None
    assert second["price"] == Decimal("319.05") and second["mrp"] == Decimal("350.00")
    assert all(row["source_type"] == "manual" and "recorded_by_id" not in row
               and "invalidation_reason" not in row for row in body["observations"])


def test_window_boundaries_pages_and_late_backfill(catalogue, series, signed_in):
    data, path = series
    client = catalogue.test_client()
    times = [OBSERVED, "2025-01-01T23:59:59.999999Z", "2025-01-02T00:00:00Z"]
    for observed in reversed(times):
        assert submit(signed_in, data | {"observed_at": observed}).status_code == 201
    result = client.get(path, query_string={"from": "2025-01-01", "to": "2025-01-01"}).json
    assert [row["observed_at"] for row in result["observations"]] == times[:2]
    exact = client.get(path, query_string={"from": "2025-01-01T05:30:00+05:30", "to": OBSERVED})
    assert exact.json["total"] == 1
    assert client.get(path + "?from=2025-02-01").json["observations"] == []
    page = client.get(path + "?per_page=2").json
    assert page["total"] == 3 and len(page["observations"]) == 2
    assert submit(signed_in, data | {"observed_at": "2024-12-30T23:00:00Z"}).status_code == 201
    page2 = client.get(path, query_string={"per_page": 2, "page": 2, "as_of": page["as_of"]}).json
    assert page2["total"] == 3 and page2["observations"][0]["observed_at"] == times[-1]
    assert client.get(path).json["total"] == 4
    for query in ("from=2025-02-29", "from=2025-01-02&to=2025-01-01", "to=bad", "basis=all",
                  "page=0", "per_page=1001", "seller_id=0", "listing_id=1&listing_id=2",
                  "as_of=2999-01-01T00:00:00Z", "from=2025-01-01T00:00:00", "unrecognized=1"):
        assert client.get(path + "?" + query).status_code == 400, query


def test_never_mix_sellers_variants_or_shipping(catalogue, series, signed_in):
    data, path = series
    client = catalogue.test_client()
    original = db.session.get(Listing, data["listing_id"])
    product = original.variant.product
    seller = original.seller
    other = Listing(variant=original.variant, seller=Seller(name="Second"), seller_sku="other")
    db.session.add(other)
    db.session.commit()
    assert submit(signed_in, data).status_code == 201
    alternative = {**data, "price": 100, "seller_id": other.seller_id, "product_id": product.id}
    del alternative["listing_id"]
    assert submit(signed_in, alternative).status_code == 201
    included = data | {"price_basis": "including_shipping", "price": 329, "shipping": "9.95"}
    assert submit(signed_in, included).status_code == 201
    assert client.get(path).status_code == 400
    selected = {"seller_id": seller.id, "variant_id": original.variant_id}
    assert client.get(path, query_string=selected).json["total"] == 1
    response = client.get(path, query_string=selected | {"basis": "including_shipping"}).json
    assert [row["price_paise"] for row in response["observations"]] == [32900]
    assert response["observations"][0]["shipping_paise"] == 995
    response = client.get(path, query_string={"seller_id": other.seller_id}).json
    assert [row["price_paise"] for row in response["observations"]] == [10000]

    second = Listing(variant=Variant(product=product, variant_key="other"),
                     seller=seller, seller_sku="B2")
    db.session.add(second)
    db.session.commit()
    assert client.get(path, query_string={"seller_id": seller.id}).status_code == 400
    assert client.get(path, query_string=selected).json["total"] == 1
    assert client.get(path, query_string={"listing_id": second.id}).json["total"] == 0
    assert submit(signed_in, alternative | {"seller_id": seller.id}).status_code == 400
    mismatch = {"listing_id": second.id, "seller_id": other.seller_id}
    assert client.get(path, query_string=mismatch).status_code == 404
    assert submit(signed_in, data | mismatch).status_code == 404


def test_reject_bad_measurements_before_writing(series, signed_in):
    data, _ = series
    for key in ("listing_id", "price", "source_reference", "observed_at", "currency"):
        assert submit(signed_in, {k: v for k, v in data.items() if k != key}).status_code == 400
    for price in (None, True, [], " ", "NaN", "1e3", "0.001", "1,000", -1, 0, 1.005,
                  "92233720368547758.08"):
        assert submit(signed_in, data | {"price": price}).status_code == 400
    for value in (None, 5, "2025-02-29T12:00:00Z", "2999-01-01T00:00:00Z", "2025-01-01",
                  "2025-01-01T00:00:00", "2025-01-01T00:00:00.0000001Z",
                  "2025-01-01T12:00:00+01:77", "0001-01-01T00:00:00+01:00"):
        assert submit(signed_in, data | {"observed_at": value}).status_code == 400
    for changes in ({"currency": "USD"}, {"availability": "maybe"}, {"price_basis": "all"},
                    {"mrp": -5}, {"shipping_paise": -1}, {"shipping": "0.999"}, {"listing_id": True},
                    {"price_paise": 1}, {"source_type": "approved_api"}, {"source_id": 1},
                    {"created_at": OBSERVED}, {"recorded_by_id": 99}, {"synthetic": False}):
        assert submit(signed_in, data | changes).status_code == 400
    raw = json.dumps(data)
    client, headers = signed_in
    for bad in ("NaN", "Infinity", "1e-99999", "1e99999999999999999999", "100.00000000000000000001"):
        result = client.post(PRICES, data=raw.replace('"319.05"', bad),
                             content_type="application/json", headers=headers)
        assert result.status_code == 400, bad
    assert db.session.scalar(select(PriceObservation)) is None
    assert db.session.scalar(select(ObservationRecorder)) is None


def test_missing_inactive_or_unapproved_records(catalogue, series, signed_in):
    data, path = series
    public = catalogue.test_client()
    for changes in ({"listing_id": 99}, {"product_id": 99}, {"seller_id": 99},
                    {"variant_id": 99}, {"source_reference": "missing"}):
        assert submit(signed_in, data | changes).status_code == 404
    assert public.get("/api/v1/products/999/prices").status_code == 404
    assert public.get(path + "?listing_id=999").status_code == 404
    assert submit(signed_in, data).status_code == 201
    listing = db.session.get(Listing, data["listing_id"])
    for obj in (listing, listing.seller, listing.variant.product):
        obj.is_active = False
        db.session.commit()
        assert submit(signed_in, data).status_code == 404
        assert public.get(path, query_string={"listing_id": listing.id}).status_code == 404
        if not isinstance(obj, Product):
            assert public.get(path).json["observations"] == []
        obj.is_active = True
        db.session.commit()
    source = db.session.scalar(select(Source))
    cutoff = public.get(path).json["as_of"]
    for status in ("pending", "revoked"):
        source.reuse_status = status
        db.session.commit()
        assert submit(signed_in, data).status_code == 403
        assert public.get(path).json["observations"] == []
        assert public.get(path, query_string={"as_of": cutoff}).json["observations"] == []
    for method in ("csv", "approved_api"):
        foreign = Source(source_type=method, reference=method, dataset_kind="synthetic",
                         reuse_status="approved")
        db.session.add(foreign)
        db.session.commit()
        assert submit(signed_in, data | {"source_reference": method}).status_code == 403
    assert db.session.scalar(select(func.count()).select_from(PriceObservation)) == 1



def test_price_access_audit_and_replacement(catalogue, series, signed_in):
    data, path = series
    client, headers = signed_in
    anonymous = catalogue.test_client()
    assert anonymous.post(PRICES, json=data).status_code == 401
    assert client.post(PRICES, json=data).status_code == 403
    assert client.get(PRICES + "/999").status_code == 404
    created = submit(signed_in, data)
    record_id = created.json["id"]
    target = f"{PRICES}/{record_id}"
    assert anonymous.get(target).status_code == 401
    assert anonymous.delete(target, headers=headers).status_code == 401
    assert client.delete(target, json={"reason": "test"}).status_code == 403
    for reason in (None, True, "", " ", "x" * 501):
        assert client.delete(target, json={"reason": reason}, headers=headers).status_code == 400
    assert client.patch(target, headers=headers, json={"price": 5}).status_code == 405
    actor = db.session.scalar(select(Administrator.id))
    before = client.get(target).json
    assert before["recorded_by_id"] == actor and before["invalidated_at"] is None
    old_cutoff = anonymous.get(path).json["as_of"]
    correction = {"reason": " Transposed digits "}
    result = client.delete(target, headers=headers, json=correction)
    assert result.status_code == 200
    assert result.json["price_paise"] == 31905
    assert result.json["invalidated_by_id"] == actor
    assert result.json["invalidation_reason"] == "Transposed digits"
    assert result.json["invalidated_at"] >= result.json["created_at"]
    assert client.delete(target, headers=headers, json=correction).status_code == 409
    assert anonymous.get(path, query_string={"as_of": old_cutoff}).json["total"] == 0
    replacement = submit(signed_in, data | {"price": "391.05"})
    assert replacement.status_code == 201 and replacement.json["id"] != record_id
    db.session.remove()
    assert client.get(target).json == result.json
    visible = anonymous.get(path)
    assert [row["price_paise"] for row in visible.json["observations"]] == [39105]
    assert "Transposed" not in visible.text and "recorded_by_id" not in visible.text
    assert db.session.scalar(select(func.count()).select_from(PriceObservation)) == 2


def test_duplicate_equivalence_and_conflicts(series, signed_in):
    data, _ = series
    assert submit(signed_in, data).status_code == 201
    retry = {"listing_id": data["listing_id"], "currency": "INR", "price_paise": 31905,
             "source_id": db.session.scalar(select(Source.id)),
             "observed_at": "2025-01-01T05:30:00+05:30"}
    duplicate = submit(signed_in, retry)
    assert duplicate.status_code == 409
    assert duplicate.json["error"]["code"] == "duplicate_observation"
    for change in ({"price_paise": 31904}, {"mrp_paise": 0}, {"availability": "out_of_stock"},
                   {"shipping_paise": 0}):
        result = submit(signed_in, retry | change)
        assert result.status_code == 409 and result.json["error"]["code"] == "observation_conflict"
    assert db.session.scalar(select(func.count()).select_from(PriceObservation)) == 1
    assert db.session.scalar(select(func.count()).select_from(ObservationRecorder)) == 1


def test_simultaneous_writes_keep_one_observation(catalogue, series, signed_in):
    data, path = series
    client, headers = signed_in
    name = catalogue.config["SESSION_COOKIE_NAME"]
    cookie = client.get_cookie(name).value
    db.session.remove()
    ready = Barrier(2, timeout=10)

    def write(price):
        writer = catalogue.test_client()
        writer.set_cookie(name, cookie)
        ready.wait()
        response = writer.post(PRICES, headers=headers, json=data | {"price": price})
        return response.status_code, response.json

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = sorted(pool.map(write, [300, 301]), key=lambda pair: pair[0])
    assert [status for status, _ in results] == [201, 409]
    assert results[1][1]["error"]["code"] == "observation_conflict"
    history = client.get(path).json
    assert history["total"] == 1
    assert history["observations"][0]["id"] == results[0][1]["id"]
    assert db.session.scalar(select(func.count()).select_from(ObservationRecorder)) == 1


def test_recorder_failure_rolls_back_price_and_guards_survive(catalogue, series, signed_in, caplog):
    data, path = series
    engine = db.engine

    def fail_recorder(connection, cursor, statement, parameters, context, many):
        if statement.startswith("INSERT INTO observation_recorders"):
            raise OperationalError("private insert", {}, RuntimeError("diagnostic"))

    event.listen(engine, "before_cursor_execute", fail_recorder)
    try:
        response = submit(signed_in, data)
    finally:
        event.remove(engine, "before_cursor_execute", fail_recorder)
    assert response.status_code == 503
    assert "private insert" not in caplog.text + response.text
    assert catalogue.test_client().get(path).json["total"] == 0
    assert submit(signed_in, data).status_code == 201
    for change in (delete(ObservationRecorder), update(ObservationRecorder).values(admin_id=99)):
        with pytest.raises(IntegrityError, match="immutable"):
            db.session.execute(change)
        db.session.rollback()
    db.session.remove()
    result = catalogue.test_cli_runner().invoke(args=["db", "downgrade"])
    assert result.exit_code == 1 and "Refusing to drop recorder" in caplog.text
    assert db.session.scalar(select(ObservationRecorder.admin_id)) is not None
