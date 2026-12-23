"""Runs before the tests."""

import os
from collections.abc import Callable, Iterator
from pathlib import Path

# These come before importing the app, and they win over .env. So the tests never call a real AI,
# never touch your saved chats and never use your real key. Every run has its own database, so two
# runs at the same time do not disturb each other.
os.environ["LLM_PROVIDER"] = "mock"
os.environ["DATABASE_URL"] = ""  # never the database of a real server
os.environ["POSTGRES_DB"] = f"maskmitra_test_{os.getpid()}"
os.environ["ENCRYPTION_KEY"] = "a-key-that-only-the-tests-use-0123456789"
os.environ["LOCAL_DEVELOPMENT"] = "no"  # as on a real server

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, delete, text
from sqlalchemy.exc import OperationalError

from app.api import auth, chat
from app.core.login import make_token
from app.db.engine import database_url, get_engine, open_session
from app.db.models import User
from app.main import app


@pytest.fixture(autouse=True)
def clean_start() -> Iterator[None]:
    """Every test starts with fresh request counts and the normal fake AI."""
    for limit in (auth.address_limit, auth.account_limit, auth.user_limit, chat.limit):
        limit.counts.clear()
    yield
    app.dependency_overrides.clear()


@pytest.fixture(scope="session")
def new_database() -> Iterator[None]:
    """Create the database for this run with the real migrations, and remove it at the end."""
    name = os.environ["POSTGRES_DB"]
    server = create_engine(database_url().set(database="postgres"), isolation_level="AUTOCOMMIT")
    try:
        with server.connect() as connection:
            connection.execute(text(f"CREATE DATABASE {name}"))
    except OperationalError:
        pytest.fail(
            "This test needs the database. Start it in the project folder with: "
            "docker compose up -d --wait",
            pytrace=False,
        )
    command.upgrade(Config(Path(__file__).parents[1] / "alembic.ini"), "head")
    yield
    get_engine().dispose()
    with server.connect() as connection:
        connection.execute(text(f"DROP DATABASE {name}"))


@pytest.fixture
def database(new_database: None) -> Iterator[None]:
    """An empty database. Everything belongs to a user, so deleting the users empties it again."""
    yield
    with open_session() as db:
        db.execute(delete(User))


@pytest.fixture
def new_user(database: None) -> Callable[[str], User]:
    """Creates accounts quickly, without a password."""

    def create(email: str) -> User:
        user = User(email=email, password_hash="not used in this test")
        with open_session() as db:
            db.add(user)
        return user

    return create


@pytest.fixture
def user(new_user: Callable[[str], User]) -> User:
    return new_user("priya@example.com")


@pytest.fixture
def browser() -> Callable[..., TestClient]:
    """Opens browsers. Give one a user, and that user is logged in."""

    def open_browser(user: User | None = None, address: str = "10.0.0.1") -> TestClient:
        client = TestClient(app, base_url="https://testserver", client=(address, 50000))
        if user:
            client.cookies.set(auth.COOKIE, make_token(user.id))
        return client

    return open_browser


@pytest.fixture
def client(browser: Callable[..., TestClient], user: User) -> TestClient:
    """The browser of a logged-in user."""
    return browser(user)
