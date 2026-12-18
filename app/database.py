"""Database connections and migration registration. Startup performs no DDL."""

from flask import Flask
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event

db = SQLAlchemy()
migrate = Migrate()


def _configure_sqlite(connection, _record):
    # SQLite defaults to disabled foreign key checks on each new connection.
    connection.execute("PRAGMA foreign_keys=ON")
    # Fire DELETE guards on the implicit deletes made by INSERT OR REPLACE.
    connection.execute("PRAGMA recursive_triggers=ON")
    # SQLite's built-in lower() only maps ASCII. Keep generated keys untouched.
    connection.create_function("ww_lower", 1, str.lower, deterministic=True)


def init_database(app: Flask) -> None:
    from . import models  # Register all mappings before Alembic inspects metadata.

    db.init_app(app)
    with app.app_context():
        if db.engine.dialect.name == "sqlite":
            event.listen(db.engine, "connect", _configure_sqlite)
    migrate.init_app(app, db)
