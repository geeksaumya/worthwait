"""Exercise the actual revision through Flask-Migrate, never create_all()."""

from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from flask_migrate import downgrade, upgrade
from sqlalchemy import inspect, select, text

from app.database import db
from app.models import Product

TABLES = {
    "products", "variants", "sellers", "listings", "sources", "datasets",
    "administrators", "price_observations", "admin_sessions",
}


def test_explicit_migration_matches_metadata_and_is_reversible(migration_app):
    assert inspect(db.engine).get_table_names() == []
    runner = migration_app.test_cli_runner()
    result = runner.invoke(args=["db", "upgrade"], catch_exceptions=False)
    assert result.exit_code == 0, result.output

    inspector = inspect(db.engine)
    assert set(inspector.get_table_names()) == TABLES | {"alembic_version"}
    with db.engine.connect() as connection:
        context = MigrationContext.configure(connection, opts={"compare_type": True})
        assert context.get_current_revision() == "0002_admin_sessions"
        assert compare_metadata(context, db.metadata) == []
        for table in db.metadata.sorted_tables:
            assert connection.execute(select(table).limit(1)).first() is None

    indexes = {index["name"]: index for index in inspector.get_indexes("price_observations")}
    assert indexes["ix_listing_observed_at"]["column_names"] == ["listing_id", "observed_at"]
    assert indexes["uq_current_observation"]["unique"]
    assert {index["name"] for index in inspector.get_indexes("products")} >= {
        "ix_products_name_key", "ix_products_category_key"
    }
    downgrade(revision="base")
    assert not TABLES.intersection(inspect(db.engine).get_table_names())
    upgrade()
    assert set(inspect(db.engine).get_table_names()) == TABLES | {"alembic_version"}


def test_repeated_upgrade_preserves_data_and_unsafe_downgrade_stops(catalogue, caplog):
    db.session.add(Product(name="Example", category="Kitchen"))
    db.session.commit()
    db.session.remove()
    upgrade()
    result = catalogue.test_cli_runner().invoke(args=["db", "downgrade", "base"])
    assert result.exit_code == 1
    assert "populated catalogue" in caplog.text
    assert set(inspect(db.engine).get_table_names()) == TABLES | {"alembic_version"}
    with db.engine.connect() as connection:
        assert connection.scalar(select(Product.name)) == "Example"
        assert connection.scalar(text("SELECT version_num FROM alembic_version")) == "0002_admin_sessions"


def test_session_revision_preserves_an_existing_catalogue(migration_app):
    upgrade(revision="0001_catalogue")
    db.session.add(Product(name="Example", category="Home"))
    db.session.commit()
    db.session.remove()
    for migrate in (upgrade, downgrade, upgrade):
        migrate()
        with db.engine.connect() as connection:
            assert connection.scalar(select(Product.name)) == "Example"
            assert inspect(connection).has_table("admin_sessions") == (migrate is upgrade)
