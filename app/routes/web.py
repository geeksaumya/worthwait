"""Server-rendered public screens. All writes remain outside these routes."""

import re
from datetime import datetime

from flask import Blueprint, g, redirect, render_template, request, url_for
from werkzeug.exceptions import NotFound

from app import catalogue, price_reads
from app.browse import browse, categories
from app.database import db
from app.fixtures import ARTWORK, savecart_sample
from app.models import Dataset
from app.models.common import utc_now
from app.price_input import price_basis
from app.prices import timestamp
from app.validation import InvalidInput, path_id, text, url
from .catalogue import page_number

web = Blueprint("web", __name__, static_folder="../static", static_url_path="/static")
PERIODS = {"7": "7 days", "30": "30 days", None: "All time"}
LINK = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//|www\.)|://", re.I)


@web.app_template_filter()
def money(value):
    if value is None:
        return "—"
    whole, fraction = f"{abs(value):.2f}".split(".")
    # INR groups digits in pairs to the left of the last three.
    parts = [whole[-3:]]
    whole = whole[:-3]
    while whole:
        parts.insert(0, whole[-2:])
        whole = whole[:-2]
    return ("−" if value < 0 else "") + "₹" + ",".join(parts) + (
        "." + fraction if fraction != "00" else ""
    )


@web.app_template_filter()
def dated(value, pattern="%d %b %Y, %H:%M"):
    if isinstance(value, str):
        value = datetime.fromisoformat(value)
    return value.strftime(pattern).lstrip("0")


@web.context_processor
def artwork():
    synthetic = g.get("synthetic", False)
    return {"images": ARTWORK if synthetic else {}, "synthetic": synthetic}


@web.before_request
def data_label():
    if request.endpoint != "web.static":
        dataset = db.session.get(Dataset, 1)
        g.synthetic = dataset is not None and dataset.kind == "synthetic"


@web.after_request
def headers(response):
    if request.endpoint != "web.static":
        response.cache_control.no_store = True
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; object-src 'none'; base-uri 'none'; "
        "form-action 'self'; frame-ancestors 'none'"
    )
    return response


def fields(values, allowed):
    if any(key not in allowed or len(items) != 1 for key, items in values.lists()):
        raise InvalidInput("Unknown or repeated field.")


@web.post("/search")
def search():
    fields(request.form, {"search", "category"})
    term = text(request.form.get("search", ""), 2048, blank=True)
    category = text(request.form.get("category", ""), 120, blank=True)
    if LINK.search(term):
        # Keep pasted URLs out of redirect targets, the browser history and access logs.
        try:
            match = catalogue.resolve_listing(url(term))
        except (InvalidInput, NotFound):
            return render_template("message.html", heading="Link not in this catalogue",
                                   message="Try a stored HTTPS link or search by name. "
                                           "No retailer was contacted."), 404
        return redirect(url_for(".detail", product_id=match["product_id"],
                                listing_id=match["listing_id"]), 303)
    return redirect(url_for(".home", search=text(term, 200, blank=True) or None,
                            category=category or None, _anchor="catalogue"), 303)


@web.get("/")
def home():
    fields(request.args, {"search", "category", "order", "page"})
    term = text(request.args.get("search", ""), 200, blank=True)
    category = text(request.args.get("category", ""), 120, blank=True)
    order = request.args.get("order", "recent")
    if order not in {"recent", "added"} or LINK.search(term):
        raise InvalidInput("Use the search form for retailer links.")
    page = page_number("page", 1, 100000)
    cards, more = browse(term, category, order, page)
    example = None
    if g.synthetic:
        try:
            catalogue.resolve_listing("https://clay-house.example/mug")
            example = "https://clay-house.example/mug"
        except NotFound:
            pass
    return render_template("home.html", term=term, category=category, categories=categories(),
                           cards=cards, order=order, page=page, more=more, example=example)


def select_offer(product):
    variant_id = path_id(request.args["variant_id"]) if "variant_id" in request.args else None
    listing_id = path_id(request.args["listing_id"]) if "listing_id" in request.args else None
    variants = product["variants"]
    for variant in variants:
        if variant_id and variant["id"] != variant_id:
            continue
        for listing in variant["listings"]:
            if not listing_id or listing["id"] == listing_id:
                return variant, listing
        if variant_id and not listing_id:
            return variant, None
    if variant_id or listing_id:
        raise NotFound()
    return (variants[0] if variants else None), None


@web.get("/products/<product_id>")
def detail(product_id):
    fields(request.args, {"listing_id", "variant_id", "days", "basis", "page"})
    product_id = path_id(product_id)
    product = catalogue.product_detail(product_id)
    variant, listing = select_offer(product)
    days = request.args.get("days")
    if days not in PERIODS:
        raise InvalidInput("Choose a supported history period.")
    basis = price_basis(request.args.get("basis", "excluding_shipping"))
    view = dict(product=product, variant=variant, listing=listing, days=days,
                periods=PERIODS, basis=basis)
    if not listing:
        return render_template("product.html", **view)

    query = {"basis": basis, "as_of": timestamp(utc_now())}
    sellers = price_reads.seller_snapshots(product_id, variant["id"], query, 1,
                                           len(variant["listings"]))
    if days:
        query["days"] = days
    selectors = {"listing_id": listing["id"]}
    coverage, summary, mrp = price_reads.summarize(product_id, selectors, query)
    page = page_number("page", 1, 100000)
    history = price_reads.history(product_id, selectors, query, page, 100)
    if page > 1 and not history["observations"]:
        raise NotFound()
    sample = None
    if coverage["latest"] and basis == "excluding_shipping":
        sample = savecart_sample(product, variant, listing, coverage["latest"])
    return render_template(
        "product.html", **view, sellers=sellers["items"], coverage=coverage,
        stats=summary.statistics(), discount=summary.discount(mrp),
        history=history, sample=sample, low_at=summary.low_at, high_at=summary.high_at,
    )


@web.get("/watchlist")
@web.get("/alerts")
def following():
    return render_template("following.html", alerts=request.path == "/alerts")
