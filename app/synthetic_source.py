"""Explicitly provision a fictional manual source on a dedicated test database."""

import re

import click
from flask import current_app
from flask.cli import with_appcontext
from sqlalchemy import select

from .database import db
from .models import Dataset, Source
from .validation import InvalidInput


def source_reference(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}", value):
        raise InvalidInput("Use a short public source label containing letters, digits, . _ or -.")
    return value


@click.command("init-test-source")
@click.argument("reference")
@with_appcontext
def init_test_source(reference):
    """Designate a store as synthetic and add a fictional manual source."""
    if current_app.config["WORTHWAIT_ENV"] == "production":
        raise click.ClickException("Synthetic sources are disabled in production.")
    try:
        source_reference(reference)
    except InvalidInput as error:
        raise click.ClickException(error.description) from None
    dataset = db.session.get(Dataset, 1)
    if dataset is None:
        dataset = Dataset(kind="synthetic")
        db.session.add(dataset)
    elif dataset.kind != "synthetic":
        raise click.ClickException("Refusing to configure a synthetic source on a real dataset.")

    matches = db.session.scalars(select(Source).filter_by(reference=reference)).all()
    if matches:
        if (len(matches) != 1 or matches[0].source_type != "manual"
                or matches[0].reuse_status != "approved"):
            raise click.ClickException("This reference is unavailable. No permissions changed.")
        click.echo(f"Synthetic manual source already configured (ID {matches[0].id}).")
        return

    source = Source(dataset=dataset, source_type="manual", reference=reference,
                    reuse_status="approved")
    db.session.add(source)
    db.session.commit()
    click.echo(f"Synthetic manual source configured (ID {source.id}). No prices added.")
