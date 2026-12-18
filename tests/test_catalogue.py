"""Exercise the catalogue over HTTP with real migrated tables."""

from datetime import datetime, timezone
import socket

import pytest
from sqlalchemy import event, func, select
from sqlalchemy.exc import OperationalError

from app.database import db
from app.models import Dataset, Listing, PriceObservation, Product, Seller, Source, Variant

PRODUCTS = "/api/v1/products"
SELLERS = "/api/v1/sellers"
RESOLVE = PRODUCTS + "/resolve"
ADMIN = "/api/v1/admin"
URL = "https://shop.example/mug/blue"


def test_catalogue_filters_pagination_and_literals(catalogue):
    client = catalogue.test_client()
    empty = {"items": [], "page": 1, "per_page": 20, "total": 0}
    assert client.get(PRODUCTS).json == client.get(SELLERS).json == empty
    for name, category in [
        ("Blue mug", "Home"), ("Mug 100%_blue", "Home"), ("Mug warmer", "Tech"),
    ]:
        db.session.add(Product(name=name, category=category))
    db.session.add(Product(name="Old mug", category="Home", is_active=False))
    db.session.add_all([Seller(name="First"), Seller(name="Second"), Seller(name="Past", is_active=False)])
    db.session.commit()

    filters = {"search": " muG ", "category": " HOME ", "per_page": 1}
    for page, expected in enumerate(["Blue mug", "Mug 100%_blue"], start=1):
        result = client.get(PRODUCTS, query_string=filters | {"page": page})
        assert result.cache_control.no_store
        assert result.status_code == 200
        assert result.json["total"] == 2 and result.json["page"] == page
        assert [row["name"] for row in result.json["items"]] == [expected]
    assert client.get(PRODUCTS, query_string=filters | {"page": 3}).json["items"] == []
    assert client.get(PRODUCTS, query_string={"search": "   "}).json["total"] == 3
    for search in ("%", "_", "%_"):
        result = client.get(PRODUCTS, query_string={"search": search})
        assert [row["name"] for row in result.json["items"]] == ["Mug 100%_blue"]
    assert client.get(PRODUCTS, query_string={"search": "' OR 1=1 --"}).json == empty
    assert client.get(PRODUCTS, query_string={"category": "Hom"}).json == empty
    page = client.get(SELLERS + "?page=2&per_page=1").json
    assert page["total"] == 2 and page["items"][0]["name"] == "Second"


def test_accented_search_on_both_engines(catalogue):
    db.session.add(Product(name="CAFÉ Press", category="Café"))
    db.session.commit()
    for search, category in [("café", "CAFÉ"), ("FÉ", "café"), ("PRESS", "café")]:
        result = catalogue.test_client().get(
            PRODUCTS, query_string={"search": search, "category": category}
        )
        assert result.json["total"] == 1


def test_bad_queries_and_unknown_resources(catalogue):
    client = catalogue.test_client()
    for suffix in ("?page=0", "?page=3.5", "?page=100001", "?page=-1", "?page=1&page=2",
                   "?per_page=101", "?category=" + "a" * 121, "?search=" + "a" * 201,
                   "?search=%00", "?order=asc", "/0", "/2147483648", "/abc", "/1?page=1"):
        result = client.get(PRODUCTS + suffix)
        assert result.status_code == 400, suffix
        assert result.json["error"]["code"] == "bad_request"
    assert client.get(SELLERS + "?category=Home").status_code == 400
    assert client.get(PRODUCTS + "/42").status_code == 404
    assert client.post(PRODUCTS, json={}).status_code == 405
    assert client.delete(PRODUCTS + "/42").status_code == 405


def test_listing_resolution_is_local_and_exact(catalogue, monkeypatch, caplog):
    client = catalogue.test_client()
    product = Product(name="Demo", category="Home")
    variant = Variant(product=product, variant_key="blue")
    listing = Listing(variant=variant, seller=Seller(name="Example"), seller_sku="01",
                      canonical_url=URL)
    db.session.add(listing)
    db.session.commit()
    expected = {"product_id": product.id, "variant_id": variant.id,
                "listing_id": listing.id, "seller_id": listing.seller_id}
    db.session.remove()

    def no_network(*args, **kwargs):
        pytest.fail("Unexpected DNS lookup or connection")

    monkeypatch.setattr(socket, "getaddrinfo", no_network)
    monkeypatch.setattr(socket, "create_connection", no_network)
    result = client.post(RESOLVE, json={"url": f" {URL} "})
    assert result.status_code == 200 and result.json == expected
    for invalid in ("http://shop.example/a", "https://localhost/a", "https://127.0.0.1/a",
                    "https://[::1]/", "https://127.1/a", "https://bad host.example",
                    "https://proxy.local/", "https://shop.example:90000", "https://[bad",
                    "https://user@127.0.0.1", "https://shop.example\\bad", "file:///tmp/a",
                    "https://shop.example/a#b", None, 8, [], "a" * 2049):
        assert client.post(RESOLVE, json={"url": invalid}).status_code == 400
    for unknown in (URL + "?private=opaque-value", URL.upper(), "https://unknown.example/a"):
        result = client.post(RESOLVE, json={"url": unknown})
        assert result.status_code == 404 and unknown not in result.text
    assert "opaque-value" not in caplog.text
    inactive = db.session.get(Listing, expected["listing_id"])
    inactive.is_active = False
    db.session.commit()
    assert client.post(RESOLVE, json={"url": URL}).status_code == 404
    assert client.get(f"{PRODUCTS}/{expected['product_id']}").json["variants"][0]["listings"] == []


def test_management_requires_session_and_csrf(catalogue, signed_in):
    client, headers = signed_in
    anonymous = catalogue.test_client()
    for method, path in [
        ("POST", "/products"), ("PATCH", "/products/1"), ("POST", "/sellers"),
        ("PATCH", "/sellers/1"), ("POST", "/products/1/variants"), ("POST", "/variants/1/listings"),
    ]:
        assert anonymous.open(ADMIN + path, method=method, headers=headers).status_code == 401
        assert client.open(ADMIN + path, method=method, json={}).status_code == 403
    for path in ("/products/1", "/sellers/1"):
        assert anonymous.get(ADMIN + path).status_code == 401
        assert client.get(ADMIN + path).status_code == 404
        assert client.patch(ADMIN + path, json={"name": "Demo"}, headers=headers).status_code == 404
        assert client.delete(ADMIN + path, headers=headers).status_code == 405


def test_management_validates_before_persistence(signed_in):
    client, headers = signed_in
    target = ADMIN + "/products"
    valid = {"name": " Demo ", "category": " Home "}
    for payload in ([], {}, None, {"name": "Demo"}, {"category": "Home"}, {"id": 1},
                    valid | {"name": " "}, valid | {"brand": 3}, valid | {"image_url": "/local"},
                    valid | {"name": "\ud800"}, valid | {"brand": "b" * 121},
                    valid | {"attributes": {"size": []}}, valid | {"attributes": {"x": 1, " x": 2}},
                    valid | {"variant_key": None}, valid | {"is_active": False}):
        assert client.post(target, headers=headers, json=payload).status_code == 400
    for raw in (b"{", b'{"name":"a","name":"b","category":"c"}', b"\xff", b"[" * 2000):
        response = client.post(target, data=raw, content_type="application/json", headers=headers)
        assert response.status_code == 400 and response.is_json
    assert client.post(target, data=valid, headers=headers).status_code == 400
    assert client.post(target, json=valid | {"name": "a" * 32768}, headers=headers).status_code == 413
    assert client.post(ADMIN + "/sellers", json={"name": 5}, headers=headers).status_code == 400
    assert client.get(PRODUCTS).json["total"] == client.get(SELLERS).json["total"] == 0
    created = client.post(target, json=valid, headers=headers)
    assert created.status_code == 201
    assert created.json["variants"][0]["variant_key"] == "default"
    record = f"{target}/{created.json['id']}"
    for payload in ({"name": "Changed", "is_active": 0}, {"category": None}, {"id": 2}, {}):
        assert client.patch(record, json=payload, headers=headers).status_code == 400
    assert client.get(record).json["name"] == "Demo"


def test_public_identity_management_and_preserved_history(catalogue, signed_in):
    client, headers = signed_in
    public = catalogue.test_client()

    def post(path, payload):
        response = client.post(ADMIN + path, headers=headers, json=payload)
        assert response.status_code == 201, response.json
        return response.json

    seller = post("/sellers", {"name": " Shop ", "website_url": "https://shop.example"})
    other = post("/sellers", {"name": "Other"})
    product = post("/products", {"name": " Demo mug ", "category": " Kitchen ",
                                  "variant_key": "blue", "attributes": {"ml": 350},
                                  "brand": "Example", "description": "Ceramic"})
    assert product["name"] == "Demo mug" and product["category"] == "Kitchen"
    assert product["created_at"].endswith("+00:00")
    assert product["variants"][0]["attributes"] == {"ml": 350}
    path = f"/products/{product['id']}"
    shop = f"/sellers/{seller['id']}"
    blue = product["variants"][0]["id"]
    red = post(path + "/variants", {"variant_key": "red"})["id"]
    listings = f"/variants/{blue}/listings"
    data = {"seller_id": seller["id"], "seller_sku": "B1", "canonical_url": URL}
    first = post(listings, data)
    second = post(listings, {"seller_id": other["id"], "seller_sku": "B1"})
    assert first["seller"]["name"] == "Shop"
    for conflict in (data | {"canonical_url": None}, data | {"seller_sku": "B2"}):
        assert client.post(ADMIN + listings, json=conflict, headers=headers).status_code == 409
    assert client.post(ADMIN + path + "/variants", json={"variant_key": "red"},
                       headers=headers).status_code == 409
    for bad_id, status in ((True, 400), (-1, 400), (2**31, 400), (999, 404)):
        result = client.post(ADMIN + listings, json=data | {"seller_id": bad_id}, headers=headers)
        assert result.status_code == status
    post(f"/variants/{red}/listings", {"seller_id": seller["id"], "seller_sku": "R1"})
    assert db.session.scalar(select(func.count()).select_from(Listing)) == 3
    assert db.session.scalar(select(func.count()).select_from(Variant)) == 2

    # Insert one isolated synthetic point directly to verify archival behavior.
    source = Source(dataset=Dataset(kind="synthetic"), source_type="manual", reuse_status="approved")
    db.session.add(PriceObservation(listing_id=first["id"], source=source, price_paise=24000,
                                   observed_at=datetime(2025, 1, 1, tzinfo=timezone.utc)))
    db.session.commit()
    db.session.remove()
    result = client.patch(ADMIN + shop, json={"name": "New shop", "is_active": False}, headers=headers)
    assert result.status_code == 200 and not result.json["is_active"]
    assert public.get(SELLERS).json["total"] == 1
    assert public.post(RESOLVE, json={"url": URL}).status_code == 404
    variants = public.get("/api/v1" + path).json["variants"]
    assert [item["id"] for item in variants[0]["listings"]] == [second["id"]]
    assert not variants[1]["listings"]
    assert len(client.get(ADMIN + path).json["variants"][0]["listings"]) == 2
    assert client.post(ADMIN + listings, json=data, headers=headers).status_code == 400
    assert client.patch(ADMIN + shop, json={"is_active": True}, headers=headers).status_code == 200

    changes = {"name": "Updated", "brand": None, "is_active": False}
    assert client.patch(ADMIN + path, json=changes, headers=headers).status_code == 200
    assert public.get(PRODUCTS).json["total"] == 0
    assert public.get("/api/v1" + path).status_code == 404
    assert public.post(RESOLVE, json={"url": URL}).status_code == 404
    assert client.get(ADMIN + path).json["brand"] is None
    assert client.patch(ADMIN + path, json={"is_active": True}, headers=headers).status_code == 200
    db.session.remove()
    assert public.get(PRODUCTS + "?search=updated").json["total"] == 1
    assert public.post(RESOLVE, json={"url": URL}).json["listing_id"] == first["id"]
    assert db.session.scalar(select(PriceObservation.price_paise)) == 24000


def test_database_error_rolls_back_and_redacts(catalogue, signed_in, caplog):
    client, headers = signed_in
    engine = db.engine

    def fail_insert(connection, cursor, statement, parameters, context, many):
        if statement.startswith("INSERT INTO variants"):
            raise OperationalError("confidential statement", {}, RuntimeError("private details"))

    event.listen(engine, "before_cursor_execute", fail_insert)
    try:
        result = client.post(ADMIN + "/products", headers=headers,
                             json={"name": "Example", "category": "Home"})
    finally:
        event.remove(engine, "before_cursor_execute", fail_insert)
    assert result.status_code == 503
    assert "private details" not in result.text + caplog.text
    assert "confidential statement" not in result.text + caplog.text
    assert client.get(PRODUCTS).json["total"] == 0


def test_unexpected_failure_returns_generic_json(app, monkeypatch):
    def unavailable(*args):
        raise RuntimeError("internal diagnostic")

    app.config["PROPAGATE_EXCEPTIONS"] = False
    monkeypatch.setattr("app.catalogue.products", unavailable)
    result = app.test_client().get(PRODUCTS)
    assert result.status_code == 500
    assert result.json == {
        "error": {"code": "internal_server_error", "message": "Internal Server Error"}
    }
    assert result.cache_control.no_store
