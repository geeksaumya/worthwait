"""Analysis uses the same fictional, approved rows as public price history."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json
from secrets import token_urlsafe

import pytest
from sqlalchemy import event, insert

from app.database import db
from app.models import (
    Administrator, Dataset, Listing, PriceObservation, Product, Seller, Source, Variant,
)

DAY = timedelta(days=1)
START = datetime(2025, 1, 1, 10, tzinfo=timezone.utc)
CUTOFF = START + 36 * DAY


@pytest.fixture
def offer(catalogue):
    product = Product(name="Speckled mug", category="Home")
    listing = Listing(variant=Variant(product=product, variant_key="350ml"),
                      seller=Seller(name="Clay House"), seller_sku="MUG")
    source = Source(dataset=Dataset(kind="synthetic"), source_type="manual",
                    reference="sample", reuse_status="approved")
    db.session.add_all([listing, source])
    db.session.commit()
    return listing, source


def add(offer, price, when, **changes):
    listing, source = offer
    values = dict(listing=listing, source=source, observed_at=when, created_at=when,
                  price_paise=price, availability="in_stock", mrp_paise=45000)
    point = PriceObservation(**(values | changes))
    db.session.add(point)
    return point


def endpoint(offer, route):
    return f"/api/v1/products/{offer[0].variant.product_id}/{route}"


def read(client, offer, route, **query):
    response = client.get(endpoint(offer, route), query_string={"as_of": CUTOFF.isoformat()} | query)
    assert response.status_code == 200, response.text
    assert response.cache_control.no_store and response.json["synthetic"] is True
    return response.json


def test_full_and_trailing_windows_match_preview(catalogue, offer):
    client = catalogue.test_client()
    for i, amount in enumerate([35000, 34000, 36000, 32900, 31900, 30000]):
        add(offer, amount, START + 7 * i * DAY)
    db.session.commit()

    stats = read(client, offer, "analytics")
    assert stats["observation_count"] == 6 and stats["history_days"] == 35
    assert stats["average_price"] == 333 and stats["volatility_percent"] == 5.97
    assert stats["latest"]["source_reference"] == "sample"
    assert stats["largest_gap_seconds"] == 604800
    assert stats["freshness"] == "recent" and stats["stale_after_hours"] == 24
    assert stats["first_observed_at"] == "2025-01-01T10:00:00Z"
    assert stats["last_observed_at"] == "2025-02-05T10:00:00Z"
    assert stats["latest"]["observed_at"] == stats["last_observed_at"]
    assert read(client, offer, "discount-analysis")["status"] == "near_recorded_low"

    for days, count in ((30, 5), (7, 2)):
        history = read(client, offer, "prices", days=days)
        summary = read(client, offer, "analytics", days=days)
        discount = read(client, offer, "discount-analysis", days=days)
        assert history["total"] == summary["observation_count"] == discount["observation_count"] == count
        assert history["window"] == summary["window"] == discount["window"]
        assert summary["latest"] == history["observations"][-1] == discount["latest"]
        assert discount["claimed_discount_percent"] == 33.33
        assert discount["status"] == ("near_recorded_low" if count == 5 else "insufficient_history")
    assert summary["window"]["from"] == "2025-01-29T10:00:00Z"
    assert summary["average_price"] == 309.50 and summary["volatility_percent"] == 3.07
    assert summary["percentage_change"] == -5.96 and summary["price_change"] == -19
    assert summary["previous_price"] == 319
    assert discount["historical_low"] == 300 and discount["history_days"] == 7
    assert discount["method"] == "heuristic" and discount["thresholds"]["minimum_observations"] == 5


def test_empty_singleton_and_missing_mrp(catalogue, offer):
    client = catalogue.test_client()
    empty = read(client, offer, "analytics", days=7)
    assert empty["observation_count"] == 0 and empty["freshness"] == "missing"
    for key in ("current_price", "average_price", "minimum_price", "maximum_price", "history_days",
                "latest", "volatility_percent", "price_change", "largest_gap_seconds"):
        assert empty[key] is None
    assert read(client, offer, "discount-analysis")["status"] == "insufficient_history"
    add(offer, 32000, START)
    add(offer, 30000, START + 7 * DAY, mrp_paise=None)
    db.session.commit()
    selected = {"from": "2025-01-08T15:30:00+05:30", "to": "2025-01-08"}
    one = read(client, offer, "analytics", **selected)
    assert one["observation_count"] == 1 and one["current_price"] == 300
    assert one["history_days"] == 0 and one["largest_gap_seconds"] is None
    assert one["percentage_change"] is None and one["volatility_percent"] is None
    assert one["freshness"] == "stale"
    missing = read(client, offer, "discount-analysis")
    assert missing["mrp"] is None and missing["claimed_discount_percent"] is None
    assert missing["observation_count"] == 2
    assert read(client, offer, "analytics", **{"to": "2024-12-31"})["observation_count"] == 0


def test_more_than_one_history_page_without_total_overflow(catalogue, offer):
    client = catalogue.test_client()
    listing, source = offer
    peak = 2**63 - 1
    records = [
        dict(listing_id=listing.id, source_id=source.id, observed_at=START + timedelta(minutes=i),
             created_at=START + DAY, price_paise=peak if i == 1000 else peak - 1)
        for i in range(1001)
    ]
    db.session.execute(insert(PriceObservation), records)
    db.session.commit()
    history = read(client, offer, "prices", per_page=1000)
    assert len(history["observations"]) == 1000 and history["total"] == 1001
    response = client.get(endpoint(offer, "analytics"), query_string={"as_of": history["as_of"]})
    result = json.loads(response.data, parse_float=Decimal)
    assert result["observation_count"] == 1001 and result["latest"]["price_paise"] == peak
    assert result["average_price"] == Decimal("92233720368547758.06")
    assert result["price_change"] == Decimal("0.01")
    assert read(client, offer, "discount-analysis")["observation_count"] == 1001


def test_visibility_and_cutoff_shared_across_all_reads(catalogue, offer):
    client = catalogue.test_client()
    listing, source = offer
    alternate = Source(dataset_kind="synthetic", source_type="manual", reuse_status="approved",
                       reference="withdrawn")
    csv = Source(dataset_kind="synthetic", source_type="csv", reuse_status="approved", reference="file")
    actor = Administrator(username="reviewer")
    actor.set_password(token_urlsafe(24))
    db.session.add_all([actor, alternate, csv])
    db.session.flush()
    add(offer, 21000, START)
    add(offer, 100, START + DAY, source=alternate)
    add(offer, 200, START + 2 * DAY, source=csv)
    error = add(offer, 300, START + 3 * DAY)
    add(offer, 400, START + 4 * DAY, created_at=CUTOFF + DAY)
    add(offer, 500, START + 5 * DAY, price_basis="including_shipping", shipping_paise=50)
    db.session.commit()
    alternate.reuse_status = "revoked"
    error.invalidate(actor, "Private correction note")
    db.session.commit()
    for route in ("prices", "analytics", "discount-analysis"):
        data = read(client, offer, route, days=7)
        assert data.get("total", data.get("observation_count")) == 1
        assert data["window"]["to"] == "2025-01-01T10:00:00Z"
        assert "Private correction note" not in str(data)
    assert read(client, offer, "analytics")["current_price"] == 210
    assert read(client, offer, "analytics", basis="including_shipping")["current_price"] == 5
    assert read(client, offer, "analytics", as_of=(CUTOFF + DAY).isoformat())["current_price"] == 4
    assert read(client, offer, "sellers")["items"][0]["latest"]["price"] == 210
    source.reuse_status = "revoked"
    db.session.commit()
    assert read(client, offer, "sellers")["items"][0]["latest"] is None
    assert read(client, offer, "analytics")["latest"] is None
    assert read(client, offer, "discount-analysis")["current_price"] is None


def test_seller_comparison_preserves_missing_and_unavailable(catalogue, offer):
    client = catalogue.test_client()
    listing, source = offer
    add(offer, 30000, CUTOFF - DAY)
    for name, age, availability in (("Stale", 2, "in_stock"), ("Unavailable", 0, "out_of_stock"),
                                    ("Unknown", 0, "unknown"), ("Missing", None, None)):
        other = Listing(variant=listing.variant, seller=Seller(name=name), seller_sku="test")
        db.session.add(other)
        if age is not None:
            add((other, source), 500, START)
            add((other, source), 600, CUTOFF - DAY * age, availability=availability)
    add(offer, 33000, CUTOFF, price_basis="including_shipping", shipping_paise=3000)
    db.session.commit()
    path = endpoint(offer, "sellers")
    statements = []

    def count_sql(connection, cursor, statement, parameters, context, many):
        statements.append(statement)

    event.listen(db.engine, "before_cursor_execute", count_sql)
    try:
        result = client.get(path, query_string={"as_of": CUTOFF.isoformat()})
    finally:
        event.remove(db.engine, "before_cursor_execute", count_sql)
    assert result.status_code == 200 and result.json["total"] == 5
    assert len(statements) <= 3
    rows = {item["seller_name"]: item for item in result.json["items"]}
    assert rows["Clay House"]["latest"]["price"] == 300
    assert rows["Clay House"]["latest"]["source_reference"] == "sample"
    assert rows["Stale"]["freshness"] == "stale"
    assert rows["Unavailable"]["latest"]["availability"] == "out_of_stock"
    assert rows["Unavailable"]["latest"]["price"] == 6
    assert rows["Missing"]["latest"] is None and rows["Missing"]["freshness"] == "missing"
    assert [name for name, item in rows.items() if item["eligible_for_comparison"]] == ["Clay House"]
    included = read(client, offer, "sellers", basis="including_shipping")
    assert [item["latest"]["shipping_paise"] for item in included["items"] if item["latest"]] == [3000]
    assert len(read(client, offer, "sellers", page=3, per_page=2)["items"]) == 1


def test_ambiguous_or_inactive_identities(catalogue, offer):
    client = catalogue.test_client()
    listing, source = offer
    product, seller = listing.variant.product, listing.seller
    second = Listing(variant=Variant(product=product, variant_key="large"),
                     seller=seller, seller_sku="L")
    another = Listing(variant=listing.variant, seller=Seller(name="Other"), seller_sku="O")
    db.session.add_all([second, another])
    add(offer, 999, START)
    add((second, source), 123, START)
    add((another, source), 666, START)
    db.session.commit()
    for route in ("analytics", "discount-analysis", "sellers"):
        path = endpoint(offer, route)
        assert client.get(path).status_code == 400
        assert client.get(path + "?variant_id=99999").status_code == 404
        assert client.get(f"/api/v1/products/99999/{route}").status_code == 404
    assert read(client, offer, "sellers", variant_id=second.variant_id)["total"] == 1
    assert read(client, offer, "analytics", listing_id=second.id)["average_price"] == 1.23
    assert read(client, offer, "discount-analysis", seller_id=another.seller_id)["current_price"] == 6.66
    for record in (another, another.seller):
        record.is_active = False
        db.session.commit()
        assert read(client, offer, "sellers", variant_id=listing.variant_id)["total"] == 1
        assert client.get(endpoint(offer, "analytics"), query_string={"listing_id": another.id}).status_code == 404
        record.is_active = True
        db.session.commit()
    product.is_active = False
    db.session.commit()
    for route in ("analytics", "discount-analysis", "sellers"):
        assert client.get(endpoint(offer, route)).status_code == 404


def test_invalid_or_ambiguous_filters(catalogue, offer):
    client = catalogue.test_client()
    for route in ("prices", "analytics", "discount-analysis"):
        path = endpoint(offer, route)
        for query in ("days=0", "days=3651", "days=1.5", "days=7&to=2025-01-01",
                      "from=2025-01-01&days=30", "days=7&days=30", "basis=all",
                      "as_of=2999-01-01T00:00:00Z", "from=2025-02-30", "listing_id=0"):
            assert client.get(path + "?" + query).status_code == 400, query
        if route != "prices":
            assert client.get(path + "?per_page=1").status_code == 400
    for query in ("from=2025-01-01", "days=7", "page=-1", "variant_id=0", "as_of=today"):
        assert client.get(endpoint(offer, "sellers") + "?" + query).status_code == 400
