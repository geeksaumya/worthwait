"""Server-rendered catalogue, search, detail views and test fixtures."""

from datetime import datetime, timedelta, timezone
import socket
from decimal import Decimal

from sqlalchemy import select

from app.database import db
from app.models import Listing, PriceObservation, Product, Seller, Source, Variant
from app.routes.web import dated, money


def seed(app):
    result = app.test_cli_runner().invoke(args=["seed-fixtures"])
    assert result.exit_code == 0, result.output
    return result


def test_money_and_dated_filters():
    assert money(None) == "—"
    assert money(Decimal("300.00")) == "₹300"
    assert money(Decimal("319.05")) == "₹319.05"
    assert money(Decimal("1234567.50")) == "₹12,34,567.50"
    assert money(Decimal("-19.05")) == "−₹19.05"
    assert dated("2025-01-08T10:00:00+00:00", "%d %b %Y") == "8 Jan 2025"


def test_empty_catalogue_and_security_headers(catalogue):
    client = catalogue.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert b"No products yet" in response.data
    assert response.headers["Referrer-Policy"] == "no-referrer"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert "default-src 'self'" in response.headers["Content-Security-Policy"]
    assert "no-store" in response.headers["Cache-Control"]

    asset = client.get("/static/web.css")
    assert asset.status_code == 200
    assert "no-store" not in asset.headers.get("Cache-Control", "")


def test_seed_fixtures_guards_production_and_non_empty_store(catalogue):
    catalogue.config["WORTHWAIT_ENV"] = "production"
    blocked = catalogue.test_cli_runner().invoke(args=["seed-fixtures"])
    assert blocked.exit_code != 0
    assert "disabled in production" in blocked.output

    catalogue.config["WORTHWAIT_ENV"] = "development"
    first = seed(catalogue)
    assert "48 synthetic observations" in first.output

    repeated = catalogue.test_cli_runner().invoke(args=["seed-fixtures"])
    assert repeated.exit_code != 0
    assert "empty catalogue" in repeated.output


def test_home_search_filters_and_order(catalogue):
    seed(catalogue)
    client = catalogue.test_client()

    home = client.get("/")
    assert home.status_code == 200
    assert home.data.count(b'class="card"') == 4

    filtered = client.get("/?search=MUG")
    assert filtered.status_code == 200
    assert b"Speckled mug" in filtered.data
    assert filtered.data.count(b'class="card"') == 1

    by_category = client.get("/?category=Home")
    assert by_category.status_code == 200
    assert by_category.data.count(b'class="card"') == 1

    added = client.get("/?order=added")
    assert added.status_code == 200
    assert b"Recently added" in added.data

    empty = client.get("/?search=absent")
    assert empty.status_code == 200
    assert b"No matching products" in empty.data

    assert client.get("/?order=invalid").status_code == 400
    assert client.get("/?search=https://clay-house.example/mug").status_code == 400
    assert client.get("/?page=0").status_code == 400


def test_search_post_resolves_stored_link_without_network_or_url_leak(catalogue, monkeypatch):
    seed(catalogue)
    client = catalogue.test_client()

    def unexpected_network(*_args, **_kwargs):
        raise AssertionError("Search must never make outbound network calls")

    monkeypatch.setattr(socket, "getaddrinfo", unexpected_network)
    monkeypatch.setattr(socket, "create_connection", unexpected_network)

    text_search = client.post("/search", data={"search": "mug"})
    assert text_search.status_code == 303
    assert text_search.headers["Location"].endswith("/?search=mug#catalogue")

    known = client.post("/search", data={"search": "https://clay-house.example/mug"})
    assert known.status_code == 303
    assert "clay-house" not in known.headers["Location"]
    assert known.headers["Location"].startswith("/products/")

    unknown = client.post("/search", data={"search": "https://unknown.example/item"})
    assert unknown.status_code == 404
    assert b"Link not in this catalogue" in unknown.data
    assert b"No retailer was contacted" in unknown.data


def test_product_detail_chart_data_periods_sellers_and_basis(catalogue):
    seed(catalogue)
    client = catalogue.test_client()

    products = client.get("/api/v1/products?search=mug").json["items"]
    product_id = products[0]["id"]
    detail_json = client.get(f"/api/v1/products/{product_id}").json
    listings = {
        offer["seller"]["name"]: offer["id"]
        for offer in detail_json["variants"][0]["listings"]
    }

    page = client.get(f"/products/{product_id}?listing_id={listings['Clay House']}")
    assert page.status_code == 200
    assert b"Near recorded low" in page.data
    assert b"Plan in SaveCart" in page.data
    assert page.data.count(b"data-paise=") == 6
    assert b"chart.umd.min.js" in page.data

    week = client.get(f"/products/{product_id}?listing_id={listings['Clay House']}&days=7")
    assert week.status_code == 200
    assert b"Insufficient history" in week.data
    assert week.data.count(b"data-paise=") == 2

    missing = client.get(f"/products/{product_id}?listing_id={listings['Studio Oak']}")
    assert missing.status_code == 200
    assert b"No recorded prices" in missing.data
    assert b"chart.umd.min.js" not in missing.data

    inclusive = client.get(
        f"/products/{product_id}?listing_id={listings['Clay House']}&basis=including_shipping"
    )
    assert inclusive.status_code == 200
    assert b"No recorded prices" in inclusive.data

    assert client.get(f"/products/{product_id}?days=99").status_code == 400
    assert client.get(f"/products/{product_id}?listing_id={listings['Clay House']}&page=2").status_code == 404
    assert client.get("/products/99999").status_code == 404


def test_watchlist_and_alerts_pages_render(catalogue):
    client = catalogue.test_client()
    for path in ("/watchlist", "/alerts"):
        response = client.get(path)
        assert response.status_code == 200
        assert response.headers["Referrer-Policy"] == "no-referrer"


def test_production_blocks_fixtures_and_example_pages(catalogue):
    seed(catalogue)
    catalogue.config["WORTHWAIT_ENV"] = "production"
    client = catalogue.test_client()
    for path in ("/", "/products/1", "/api/v1/products", "/api/v1/admin/csrf"):
        response = client.get(path)
        assert response.status_code == 503
        assert "Speckled mug" not in response.text
    for path in ("/preview/index.html", "/preview/sample.js", "/preview/images/mug.webp"):
        assert client.get(path).status_code == 404
    for path in ("/preview/style.css", "/preview/mark.svg", "/preview/images/hero.webp"):
        with client.get(path) as result:
            assert result.status_code == 200
    assert catalogue.test_cli_runner().invoke(args=["init-test-source", "example"]).exit_code != 0


def test_unavailable_database_keeps_web_errors_private(app):
    # An unmigrated local store is a real failure path even when SELECT 1 works.
    response = app.test_client().get("/")
    assert response.status_code == 503
    assert "temporarily unavailable" in response.text
    assert "sqlite" not in response.text and "SELECT " not in response.text


def test_html_escaping_pagination_and_unlisted_variant(catalogue):
    name = '<script>alert("unsafe")</script>'
    product = Product(name=name, category="Kitchen", image_url="https://unknown.example/photo")
    variant = Variant(product=product, variant_key="Small", attributes={"size": 250})
    db.session.add(variant)
    db.session.add_all(Product(name=f"Kitchen {i}", category="Kitchen") for i in range(12))
    db.session.commit()
    client = catalogue.test_client()
    page = client.get("/")
    assert page.data.count(b'class="card"') == 12 and "Next page" in page.text
    assert client.get("/?page=2").data.count(b'class="card"') == 1
    for path in ("/?search=unsafe", f"/products/{product.id}"):
        html = client.get(path).text
        assert "&lt;script&gt;" in html and name not in html
        assert "https://unknown.example" not in html
    assert "No active sellers" in html
    assert "SaveCart" not in html
    assert client.get(f"/products/{product.id}?variant_id={variant.id + 1}").status_code == 404
    assert client.get("/?search=one&search=two").status_code == 400


def test_connected_views_follow_writes_corrections_and_source_revocation(catalogue, signed_in):
    seed(catalogue)
    client, headers = signed_in
    offer = client.post("/api/v1/products/resolve", json={"url": "https://clay-house.example/mug"}).json
    path = f"/products/{offer['product_id']}?listing_id={offer['listing_id']}"
    price = client.post("/api/v1/admin/prices", headers=headers, json={
        "listing_id": offer["listing_id"], "price": "287.05", "currency": "INR",
        "source_reference": "Sample", "observed_at": "2026-12-07T12:00:00Z",
    })
    assert price.status_code == 201
    assert "₹287.05" in client.get("/").text
    html = client.get(path).text
    assert "₹287.05" in html and "Plan in SaveCart" not in html
    response = client.delete(f"/api/v1/admin/prices/{price.json['id']}", headers=headers,
                             json={"reason": "Private test correction"})
    assert response.status_code == 200
    html = client.get(path).text
    assert "₹287.05" not in html and "₹300" in html and "Private test correction" not in html
    source = db.session.scalar(select(Source).filter_by(reference="Sample"))
    source.reuse_status = "revoked"
    db.session.commit()
    assert "No recorded prices" in client.get(path).text
    assert "₹300" not in client.get("/").text


def test_extreme_dates_belong_to_the_whole_window_across_pages(catalogue):
    result = catalogue.test_cli_runner().invoke(args=["init-test-source", "test-series"])
    assert result.exit_code == 0
    source = db.session.scalar(select(Source))
    product = Product(name="Calendar", category="Stationery")
    listing = Listing(variant=Variant(product=product, variant_key="A4"),
                      seller=Seller(name="Sample"), seller_sku="A4")
    first = datetime(2025, 1, 1, tzinfo=timezone.utc)
    for offset in range(101):
        db.session.add(PriceObservation(listing=listing, source=source,
                                       observed_at=first + timedelta(days=offset),
                                       price_paise=10000 + offset))
    db.session.commit()
    path = f"/products/{product.id}"
    client = catalogue.test_client()
    for page, length in [(1, 100), (2, 1)]:
        html = client.get(f"{path}?page={page}").text
        assert html.count("data-paise=") == length
        assert ">1 Jan 2025</time>" in html and ">11 Apr 2025</time>" in html
        assert "Statistics cover the entire period" in html
    week = client.get(path + "?days=7").text
    assert ">4 Apr 2025</time>" in week and ">1 Jan 2025</time>" not in week
