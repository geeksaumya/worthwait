"""Use the application's existing engine without copying credentials into Alembic."""

from alembic import context
from flask import current_app

from app.models.common import UTCDateTime


def render_item(kind, obj, autogen_context):
    # Revisions must be runnable even if the application later moves its ORM types.
    if kind == "type" and isinstance(obj, UTCDateTime):
        return "sa.DateTime(timezone=True)"
    return False


migration = current_app.extensions["migrate"]
db = migration.db
options = dict(migration.configure_args, target_metadata=db.metadata, render_item=render_item)


def run_migrations():
    if context.is_offline_mode():
        context.configure(dialect_name=db.engine.dialect.name, literal_binds=True, **options)
        with context.begin_transaction():
            context.run_migrations()
        return

    with db.engine.begin() as connection:
        if connection.dialect.name == "sqlite":
            # Python's legacy sqlite3 transaction mode skips BEGIN for DDL.
            connection.exec_driver_sql("BEGIN IMMEDIATE")
        context.configure(connection=connection, **options)
        with context.begin_transaction():
            context.run_migrations()


run_migrations()
