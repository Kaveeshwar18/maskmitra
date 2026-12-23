"""What matters once the app is on the internet: limits, safety headers, settings and the demo."""

import re
import subprocess
import sys
import time
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.api import mask as mask_api
from app.api.auth import address_limit
from app.core import login
from app.db.engine import database_url, open_session
from app.db.models import CheckedMessage, DetectionEvent, User
from app.detection import names
from app.detection.base import Match
from app.main import app
from app.masking.mask import mask
from app.masking.vault import Vault

PROJECT = Path(__file__).resolve().parents[2]
sys.path.append(str(PROJECT))

import make_env

Browser = Callable[..., TestClient]


# --- Big requests ------------------------------------------------------------------------------


def test_a_huge_request_is_refused_even_without_a_login(browser: Browser) -> None:
    huge = b'{"text": "' + b"x" * 200_000 + b'"}'

    def in_pieces() -> Iterator[bytes]:  # without a length at the start, as an attacker might do it
        for start in range(0, len(huge), 10_000):
            yield huge[start : start + 10_000]

    for content in (huge, in_pieces()):
        response = browser().post(
            "/api/auth/login", content=content, headers={"content-type": "application/json"}
        )
        assert response.status_code == 413


def test_the_longest_allowed_message_is_not_refused(client: TestClient) -> None:
    body = '{"text": "%s"}' % (r"\ud83d\ude00" * 5000)  # emojis, written in the longest way
    response = client.post(
        "/api/mask", content=body, headers={"content-type": "application/json"}
    )
    assert response.status_code == 200


# --- What the browser is told ------------------------------------------------------------------


def test_every_answer_has_the_safety_headers(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    def broken(text: str, vault: object) -> None:
        raise RuntimeError

    monkeypatch.setattr(mask_api, "mask", broken)
    answers = {
        200: client.get("/health"),
        404: client.get("/there-is-no-such-page"),
        500: client.post("/api/mask", json={"text": "hello"}),
    }
    for status, response in answers.items():
        assert response.status_code == status
        rules = response.headers["content-security-policy"]
        assert "default-src 'self'" in rules and "frame-ancestors 'none'" in rules
        assert "unsafe" not in rules
        assert response.headers["x-content-type-options"] == "nosniff"


@pytest.mark.parametrize("path", ["/api/conversations", "/api/auth/me", "/api/nothing-here"])
def test_no_browser_keeps_an_answer_with_real_values(client: TestClient, path: str) -> None:
    assert client.get(path).headers["cache-control"] == "no-store"


@pytest.mark.parametrize("path", ["/", "/app/", "/start.css", "/start.js", "/health"])
def test_a_browser_always_asks_for_the_newest_page(client: TestClient, path: str) -> None:
    """After an update, an old page would look for files that are gone, and stay white."""
    assert client.get(path).headers["cache-control"] == "no-cache"


def test_the_start_page_shows_what_the_app_really_makes_of_its_examples() -> None:
    """Each message stands there twice: once for the white side and once for the blue one."""
    page = (PROJECT / "frontend" / "index.html").read_text(encoding="utf-8")
    examples = re.findall(r'<p class="say[^"]*" data-say="\w+">(.*?)</p>', page)
    assert len(examples) == 6 and examples[:3] == examples[3:]

    pair = r'<span class="swap[^"]*"><span>(.*?)</span><span>(.*?)</span></span>'
    for example in examples[:3]:
        text = example.replace('<br class="wide" />', "").replace("<br />", "\n")
        typed, labelled = re.sub(pair, r"\1", text), re.sub(pair, r"\2", text)
        assert "<" not in typed and typed != labelled
        assert mask(typed, Vault())[0] == labelled


def test_the_docs_are_only_there_while_developing() -> None:
    visitor = TestClient(app)
    for address in ("/docs", "/redoc", "/openapi.json"):
        assert visitor.get(address).status_code == 404

    code = (
        "import os; os.environ['LOCAL_DEVELOPMENT'] = 'yes'\n"
        "from fastapi.testclient import TestClient; from app.main import app\n"
        "print(TestClient(app).get('/docs').status_code)"
    )
    folder = PROJECT / "backend"
    run = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=folder)
    assert run.stdout.strip() == "200"


# --- Settings of a host ------------------------------------------------------------------------


def test_the_database_address_of_a_host_is_used(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgres://maria:p%40ss@db.example:6543/shop?sslmode=require")
    address = database_url()
    assert address.drivername == "postgresql+psycopg"
    assert (address.username, address.password) == ("maria", "p@ss")
    assert (address.host, address.port, address.database) == ("db.example", 6543, "shop")
    assert address.query == {"sslmode": "require"}


def test_visitors_behind_a_host_are_told_apart(
    browser: Browser, database: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    def try_logins(address: str) -> int:
        account = {"email": f"{address}@example.com", "password": "a-made-up-password"}
        return browser().post(
            "/api/auth/login", json=account, headers={"X-Real-IP": address}
        ).status_code

    monkeypatch.setattr(address_limit, "requests", 2)
    # Without the setting, the header is ignored. Anybody could write a new address into it.
    assert [try_logins(f"203.0.113.{n}") for n in range(3)] == [401, 401, 429]

    address_limit.counts.clear()
    monkeypatch.setenv("CLIENT_ADDRESS_HEADER", "X-Real-IP")
    assert [try_logins("203.0.113.7") for _ in range(3)] == [401, 401, 429]
    assert try_logins("203.0.113.8") == 401


def test_only_two_passwords_are_checked_at_once(monkeypatch: pytest.MonkeyPatch) -> None:
    class SlowHasher:
        running = most = 0

        def hash(self, password: str) -> str:
            self.running += 1
            self.most = max(self.most, self.running)
            time.sleep(0.02)
            self.running -= 1
            return "hash"

    hasher = SlowHasher()
    monkeypatch.setattr(login, "_argon2", hasher)
    with ThreadPoolExecutor(8) as pool:
        assert list(pool.map(login.hash_password, ["secret"] * 8)) == ["hash"] * 8
    assert hasher.most == 2


def test_the_model_reads_one_message_at_a_time(monkeypatch: pytest.MonkeyPatch) -> None:
    running, most = 0, 0

    def slow_model(model: object, text: str) -> list[Match]:
        nonlocal running, most
        running += 1
        most = max(most, running)
        time.sleep(0.01)
        running -= 1
        return []

    monkeypatch.setattr(names, "find_all", slow_model)
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(names.find, ["hello"] * 8))
    assert most == 1


def test_the_settings_file_gets_new_secrets_and_is_never_overwritten(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    secrets = []
    for name in ("one", "two"):
        folder = tmp_path / name
        folder.mkdir()
        (folder / ".env.example").write_text((PROJECT / ".env.example").read_text())
        monkeypatch.setattr(make_env, "FOLDER", folder)
        make_env.main()
        text = (folder / ".env").read_text()
        found = re.findall(r"^(?:POSTGRES_PASSWORD|ENCRYPTION_KEY)=(.{40,})$", text, re.M)
        assert len(found) == 2
        assert (folder / ".env").stat().st_mode & 0o077 == 0  # nobody else can read it
        secrets += found
        make_env.main()
        assert (folder / ".env").read_text() == text
    assert len(set(secrets)) == 4


# --- The demo account --------------------------------------------------------------------------


def test_a_visitor_gets_an_own_account_with_made_up_chats(
    browser: Browser, database: None
) -> None:
    visitor = browser()
    assert visitor.post("/api/auth/demo").status_code == 204
    assert visitor.get("/api/auth/me").json() == {"role": "user"}
    chats = visitor.get("/api/conversations").json()
    assert [chat["title"][:22] for chat in chats][::-1] == [
        "Is [REMOVED_PASSWORD] ",
        "mera naam [NAME_1] hai",
        "Write a short letter t",
    ]
    for chat in chats:
        for message in visitor.get(f"/api/conversations/{chat['id']}").json():
            # Every label has its value back. Only a removed password stays removed.
            assert re.findall(r"\[[A-Z_]+[0-9]*\]", message["text"]) in ([], ["[REMOVED_PASSWORD]"])

    # A chat of the demo can be continued, and the labels go on.
    body = {"text": "Is 98765-43210 my number?", "conversation_id": chats[0]["id"]}
    assert visitor.post("/api/chat", json=body).json()["masked_text"] == "Is [PHONE_1] my number?"

    another = browser()
    another.post("/api/auth/demo")
    assert another.get(f"/api/conversations/{chats[0]['id']}").status_code == 404
    assert len(visitor.get("/api/conversations").json()) == 3  # the first visitor keeps the demo


def test_the_made_up_chats_do_not_count_in_the_dashboard(
    browser: Browser, database: None
) -> None:
    visitor = browser()
    visitor.post("/api/auth/demo")
    with open_session() as db:
        assert db.scalar(select(func.count()).select_from(CheckedMessage)) == 0
        assert db.scalar(select(func.count()).select_from(DetectionEvent)) == 0
    visitor.post("/api/chat", json={"text": "My PAN is ABCPE1234F"})
    with open_session() as db:
        assert db.scalar(select(func.count()).select_from(CheckedMessage)) == 1


def test_demo_accounts_are_deleted_after_a_day(browser: Browser, user: User) -> None:
    browser().post("/api/auth/demo")
    two_days_ago = datetime.now(UTC) - timedelta(days=2)
    with open_session() as db:
        for account in db.scalars(select(User)):
            account.created_at = two_days_ago  # the demo account, and a real one
    browser().post("/api/auth/demo")
    with open_session() as db:
        emails = db.scalars(select(User.email)).all()
    assert user.email in emails  # real accounts stay
    assert len(emails) == 2


def test_nobody_can_log_in_to_a_demo_account_with_a_password(
    browser: Browser, database: None
) -> None:
    browser().post("/api/auth/demo")
    with open_session() as db:
        email = db.scalar(select(User.email))
    for password in ("no password", "a-made-up-password"):
        account = {"email": email, "password": password}
        assert browser().post("/api/auth/login", json=account).status_code == 401
