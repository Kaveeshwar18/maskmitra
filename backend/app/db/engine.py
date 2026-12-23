"""The connection to the PostgreSQL database."""

import os
from contextlib import AbstractContextManager
from functools import lru_cache
from pathlib import Path

from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import URL, Engine, create_engine, make_url
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session, sessionmaker

from app.core.settings import SettingsError, required

MIGRATIONS = Path(__file__).resolve().parents[2] / "migrations"


def database_url() -> URL:
    """A host gives the whole address in DATABASE_URL. At home, it is put together here."""
    if address := os.environ.get("DATABASE_URL"):
        return make_url(address).set(drivername="postgresql+psycopg")
    return URL.create(
        "postgresql+psycopg",
        username="maskmitra",
        password=required("POSTGRES_PASSWORD"),
        host=os.environ.get("POSTGRES_HOST", "127.0.0.1"),
        port=int(os.environ.get("POSTGRES_PORT", "5433")),  # both the same as in docker-compose.yml
        database=os.environ.get("POSTGRES_DB", "maskmitra"),
    )


@lru_cache  # one engine for the whole app, because it keeps connections open for reuse
def get_engine() -> Engine:
    return create_engine(
        database_url(),
        hide_parameters=True,  # keeps the values of a failed command out of the error text
        pool_pre_ping=True,  # replaces connections that died, for example after a restart
        connect_args={"connect_timeout": 20},  # seconds. A sleeping database has to wake up first
    )


def open_session() -> AbstractContextManager[Session]:
    """Use it as `with open_session() as db:`. It saves everything at the end, or nothing."""
    return sessionmaker(get_engine(), expire_on_commit=False).begin()


def check_database() -> None:
    """Stop the app at the start, with a clear message, if the database is not ready."""
    try:
        with get_engine().connect() as connection:
            version = MigrationContext.configure(connection).get_current_revision()
    except OperationalError as error:
        raise SettingsError(
            "The database cannot be used. Start it in the project folder with: "
            f"docker compose up -d --wait\nIt said: {error.orig}"
        ) from None
    if version != ScriptDirectory(str(MIGRATIONS)).get_current_head():
        raise SettingsError("The tables are not up to date. Run: .venv/bin/alembic upgrade head")
