"""Install the fixed fictional catalogue only on explicit operator request."""

import json
from datetime import datetime, timedelta
from pathlib import Path

import click
from flask import current_app
from flask.cli import with_appcontext
from sqlalchemy import select

from .database import db
from .models import Dataset, Listing, PriceObservation, Product, Seller, Source, Variant

FIXTURES = json.loads(Path(__file__).with_name("fixtures.json").read_text())
ARTWORK = {f"https://images.example/{item['id']}.webp": item["id"] for item in FIXTURES}


def savecart_sample(product, variant, listing, latest):
    """Offer a link only when the standalone sample still describes this exact quote."""
    for item in FIXTURES:
        if (product["name"], variant["variant_key"]) != (item["name"], item["variant"]):
            continue
        for store in item["stores"]:
            if (listing["canonical_url"] == store["url"] and store["prices"]
                    and listing["seller"]["name"] == store["seller"]
                    and latest["price_paise"] == store["prices"][-1]):
                return store["id"]
    return None


@click.command("seed-fixtures")
@with_appcontext
def seed_fixtures():
    """Load fixed synthetic examples into a new development catalogue."""
    if current_app.config["WORTHWAIT_ENV"] == "production":
        raise click.ClickException("Fixture installation is disabled in production.")
    for model in (Dataset, Product, Seller):
        if db.session.scalar(select(model.id).limit(1)) is not None:
            raise click.ClickException("Use an empty catalogue. No changes made.")

    source = Source(dataset=Dataset(kind="synthetic"), source_type="manual",
                    reference="Sample", reuse_status="approved")
    sellers = {}
    for item in FIXTURES:
        product = Product(name=item["name"], brand=item["brand"], category=item["category"],
                          image_url=f"https://images.example/{item['id']}.webp")
        variant = Variant(product=product, variant_key=item["variant"])
        for store in item["stores"]:
            name = store["seller"]
            if name not in sellers:
                sellers[name] = Seller(name=name)
            listing = Listing(variant=variant, seller=sellers[name], seller_sku=store["id"],
                              canonical_url=store["url"])
            db.session.add(listing)
            for week, price in enumerate(store["prices"]):
                observed = datetime.fromisoformat(store["first"]) + timedelta(weeks=week)
                db.session.add(PriceObservation(
                    listing=listing, source=source, price_paise=price, mrp_paise=store["mrp"],
                    availability="in_stock", observed_at=observed,
                ))
    db.session.commit()
    click.echo("Loaded four fictional products and 48 synthetic observations.")
