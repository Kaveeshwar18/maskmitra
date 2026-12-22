"""Accounts, the login cookie, and who may do what. All data is fake."""

import time
from collections.abc import Callable
from uuid import uuid4

import pytest
from cryptography.fernet import InvalidToken
from fastapi.testclient import TestClient
from sqlalchemy import delete

import create_admin
from app.api.auth import COOKIE
from app.core import limits
from app.core.crypto import decrypt, encrypt, fernet, keyed_hash
from app.core.login import LOGIN_SECONDS
from app.db.engine import open_session
from app.db.models import User
from app.db.users import find_user
from app.main import app

Browser = Callable[..., TestClient]

ASHA = {"email": "asha@example.com", "password": "a-made-up-password"}


def test_register_log_out_and_log_in_again(browser: Browser, database: None) -> None:
    asha = browser()
    assert asha.get("/api/conversations").status_code == 401
    assert asha.post("/api/auth/register", json=ASHA).status_code == 204
    assert asha.get("/api/conversations").status_code == 200
    assert asha.post("/api/auth/logout").status_code == 204
    assert asha.get("/api/conversations").status_code == 401
    assert asha.post("/api/auth/login", json=ASHA).status_code == 204
    assert asha.get("/api/conversations").status_code == 200


@pytest.mark.parametrize(
    "method, path",
    [
        (method, path)
        for path, methods in app.openapi()["paths"].items()
        for method in methods
        if path != "/health" and not path.startswith("/api/auth/")
    ],
)
def test_everything_else_needs_a_login(browser: Browser, method: str, path: str) -> None:
    """Reads the list of addresses from the app itself, so a new one cannot be forgotten."""
    path = path.replace("{conversation_id}", str(uuid4()))
    response = browser().request(method, path, json={"text": "hello"})
    assert response.status_code == 401
    assert response.json() == {"detail": "Please log in."}


def test_nobody_can_register_as_an_admin(browser: Browser, database: None) -> None:
    browser().post("/api/auth/register", json=ASHA | {"role": "admin", "is_admin": True})
    assert find_user(ASHA["email"]).role == "user"


def test_the_password_is_stored_as_an_argon2_hash(browser: Browser, database: None) -> None:
    browser().post("/api/auth/register", json=ASHA)
    stored = find_user(ASHA["email"]).password_hash
    assert stored.startswith("$argon2id$")
    assert ASHA["password"] not in stored


def test_one_email_gets_one_account(browser: Browser, database: None) -> None:
    browser().post("/api/auth/register", json=ASHA)
    again = {"email": " Asha@Example.COM ", "password": "another-password"}
    response = browser().post("/api/auth/register", json=again)
    assert response.status_code == 409
    assert "set-cookie" not in response.headers
    assert browser().post("/api/auth/login", json=again).status_code == 401
    assert browser().post("/api/auth/login", json=ASHA).status_code == 204  # still the old one


def test_a_wrong_password_and_an_unknown_email_look_the_same(
    browser: Browser, database: None
) -> None:
    browser().post("/api/auth/register", json=ASHA)
    wrong = browser().post("/api/auth/login", json=ASHA | {"password": "wrong-password"})
    unknown = browser().post("/api/auth/login", json=ASHA | {"email": "nobody@example.com"})
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json() == {"detail": "Wrong email or password."}
    assert "set-cookie" not in wrong.headers


@pytest.mark.parametrize(
    "change", [{"password": "Ab1!xyz"}, {"password": "x" * 129}, {"email": "asha"}, {"email": "a@b"}]
)
def test_bad_details_are_refused_without_repeating_them(browser: Browser, change: dict) -> None:
    response = browser().post("/api/auth/register", json=ASHA | change)
    assert response.status_code == 422
    assert ASHA["password"] not in response.text
    assert "Ab1!xyz" not in response.text and "xxx" not in response.text


# --- The cookie --------------------------------------------------------------------------------


def test_the_cookie_is_protected(
    browser: Browser, database: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("LOCAL_DEVELOPMENT")  # a forgotten setting must mean the safe choice
    cookie = browser().post("/api/auth/register", json=ASHA).headers["set-cookie"]
    for rule in ["HttpOnly", "Secure", "SameSite=strict", f"Max-Age={LOGIN_SECONDS}"]:
        assert rule in cookie

    monkeypatch.setenv("LOCAL_DEVELOPMENT", "yes")  # only this makes it work without HTTPS
    cookie = browser().post("/api/auth/login", json=ASHA).headers["set-cookie"]
    assert "Secure" not in cookie
    assert "HttpOnly" in cookie and "SameSite=strict" in cookie


def test_only_a_fresh_token_from_us_is_accepted(browser: Browser, user: User) -> None:
    def status(token: str | bytes) -> int:
        cookie = f"{COOKIE}=".encode() + (token if isinstance(token, bytes) else token.encode())
        return browser().get("/api/conversations", headers={"cookie": cookie}).status_code

    def token_made(seconds_ago: int, job: str = "logins") -> str:
        now = int(time.time())
        return fernet(job).encrypt_at_time(user.id.bytes, now - seconds_ago).decode()

    good = token_made(LOGIN_SECONDS - 60)
    assert status(good) == 200
    assert status(token_made(LOGIN_SECONDS + 60)) == 401  # too old
    assert status(good[:-10] + "AAAAAAAAA=") == 401  # changed
    assert status(str(user.id)) == 401
    assert status(b"\xff\xfe") == 401
    # A stored value is encrypted with another key, so it can never be used as a login.
    assert status(token_made(0, job="values")) == 401


def test_a_deleted_account_is_logged_out_at_once(client: TestClient, user: User) -> None:
    assert client.get("/api/conversations").status_code == 200
    with open_session() as db:
        db.execute(delete(User).where(User.id == user.id))
    assert client.get("/api/conversations").status_code == 401


# --- Guessing passwords ------------------------------------------------------------------------


def test_guessing_the_password_of_one_account_is_stopped(
    browser: Browser, database: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    now = 900_000.0
    monkeypatch.setattr(limits, "time", lambda: now)
    browser().post("/api/auth/register", json=ASHA)
    guess = ASHA | {"password": "wrong-password"}
    # Every guess comes from another address, as an attacker with many computers would do it.
    tries = [browser(address=f"10.0.1.{n}").post("/api/auth/login", json=guess) for n in range(11)]
    assert [response.status_code for response in tries] == [401] * 10 + [429]
    assert "15 minutes" in tries[-1].json()["detail"]
    assert browser().post("/api/auth/login", json=ASHA).status_code == 429  # even the right one

    now += 15 * 60
    assert browser().post("/api/auth/login", json=ASHA).status_code == 204


def test_trying_many_accounts_from_one_address_is_stopped(
    browser: Browser, database: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(limits, "time", lambda: 900_000.0)
    for number in range(60):
        login = ASHA | {"email": f"user{number}@example.com"}
        assert browser().post("/api/auth/login", json=login).status_code == 401
    assert browser().post("/api/auth/login", json=ASHA).status_code == 429
    assert browser().post("/api/auth/register", json=ASHA).status_code == 429
    assert browser(address="10.0.0.2").post("/api/auth/register", json=ASHA).status_code == 204


# --- Keys --------------------------------------------------------------------------------------


def test_encrypted_values_need_our_key(monkeypatch: pytest.MonkeyPatch) -> None:
    encrypted = encrypt("98765 43210")
    assert decrypt(encrypted) == "98765 43210"
    assert encrypt("98765 43210") != encrypted  # so equal values cannot be spotted
    hashed = keyed_hash("98765 43210")
    assert keyed_hash("98765 43210") == hashed

    monkeypatch.setenv("ENCRYPTION_KEY", "somebody-elses-key-0123456789-0123456789")
    assert keyed_hash("98765 43210") != hashed
    with pytest.raises(InvalidToken):
        decrypt(encrypted)


# --- The command for admins --------------------------------------------------------------------


def run_create_admin(monkeypatch: pytest.MonkeyPatch, email: str, *passwords: str) -> None:
    answers = iter(passwords)
    monkeypatch.setattr("builtins.input", lambda question: email)
    monkeypatch.setattr(create_admin, "getpass", lambda question: next(answers))
    create_admin.main()


def test_the_command_creates_an_admin(
    browser: Browser, database: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    run_create_admin(monkeypatch, "Asha@example.com", ASHA["password"], ASHA["password"])
    assert find_user(ASHA["email"]).role == "admin"
    assert browser().post("/api/auth/login", json=ASHA).status_code == 204


@pytest.mark.parametrize(
    "email, passwords, problem",
    [
        ("asha@example.com", ["a-made-up-password", "a-made-up-passwrod"], "different"),
        ("asha@example.com", ["tiny", "tiny"], "at least 8 characters"),
        ("asha", ["a-made-up-password"] * 2, "email"),
        ("priya@example.com", ["a-made-up-password"] * 2, "already has an account"),
    ],
)
def test_the_command_explains_problems_and_changes_nothing(
    monkeypatch: pytest.MonkeyPatch, user: User, email: str, passwords: list[str], problem: str
) -> None:
    with pytest.raises(SystemExit) as stopped:
        run_create_admin(monkeypatch, email, *passwords)
    assert problem in str(stopped.value)
    assert not any(password in str(stopped.value) for password in passwords)
    assert find_user("asha@example.com") is None
    assert find_user(user.email).role == "user"
