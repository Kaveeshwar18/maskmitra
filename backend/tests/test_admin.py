"""The dashboard's numbers: for admins only, and only numbers. All data is fake."""

import re
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from app.api.admin import INDIA
from app.db.engine import open_session
from app.db.models import CheckedMessage, Conversation, DetectionEvent, Message, User
from app.main import app

URL = "/api/admin/stats"


@pytest.fixture
def admin(browser: Callable[..., TestClient], database: None) -> TestClient:
    boss = User(email="boss@example.com", password_hash="not used", role="admin")
    with open_session() as db:
        db.add(boss)
    return browser(boss)


def add_event(user: User, data_type: str, when: datetime) -> None:
    with open_session() as db:
        db.add(
            DetectionEvent(
                user_id=user.id, data_type=data_type, detector="t", confidence=1, created_at=when
            )
        )


def test_a_normal_user_gets_403_everywhere_under_admin(client: TestClient) -> None:
    addresses = [path for path in app.openapi()["paths"] if path.startswith("/api/admin/")]
    assert URL in addresses
    for address in addresses:
        response = client.get(address)
        assert response.status_code == 403
        assert response.json() == {"detail": "Only admins can open this."}


def test_a_changed_role_counts_at_once(admin: TestClient, client: TestClient, user: User) -> None:
    assert client.get("/api/auth/me").json() == {"role": "user"}
    assert admin.get("/api/auth/me").json() == {"role": "admin"}
    with open_session() as db:
        db.get(User, user.id).role = "admin"
    assert client.get(URL).status_code == 200


def test_an_admin_sees_only_counts(admin: TestClient, client: TestClient) -> None:
    text = "My PAN is ABCPE1234F, call 98765 43210 or 9123456789. password is Rocky@123"
    chat = client.post("/api/chat", json={"text": text}).json()
    client.post("/api/chat", json={"text": "hello", "conversation_id": chat["conversation_id"]})

    answer = admin.get(URL)
    stats = answer.json()
    assert stats["messages_checked"] == 2
    assert stats["items_hidden"] == 4
    assert stats["by_type"] == {"PHONE": 2, "PAN": 1, "PASSWORD": 1}
    # The whole answer is numbers, days, and the names of the types. There is no room for text.
    names = {"start", "end", "messages_checked", "items_hidden", "by_type", "by_day"}
    assert set(stats) == names
    for value in [*stats["by_type"].values(), stats["messages_checked"], stats["items_hidden"]]:
        assert type(value) is int
    for day in stats["by_day"]:
        assert set(day) == {"day", "messages", "items"}
        assert re.fullmatch(r"\d{4}-\d\d-\d\d", day["day"])
        assert type(day["messages"]) is type(day["items"]) is int
    for private in ["ABCPE1234F", "98765", "9123456789", "Rocky", "PAN_1", "hello", "example.com"]:
        assert private not in answer.text

    # Being an admin does not open other people's chats either.
    assert admin.get(f"/api/conversations/{chat['conversation_id']}").status_code == 404


def test_deleting_a_chat_does_not_change_the_totals(admin: TestClient, client: TestClient) -> None:
    chat = client.post("/api/chat", json={"text": "My PAN is ABCPE1234F"}).json()
    before = admin.get(URL).json()
    client.delete(f"/api/conversations/{chat['conversation_id']}")
    assert admin.get(URL).json() == before
    assert before["messages_checked"] == before["items_hidden"] == 1


def test_filters_for_date_and_type(admin: TestClient, user: User) -> None:
    for day, data_type in [(1, "PAN"), (2, "PAN"), (2, "PHONE"), (4, "PAN")]:
        add_event(user, data_type, datetime(2026, 5, day, 12, tzinfo=UTC))
    with open_session() as db:
        for day in (2, 3, 9):  # the last one is outside the chosen dates
            when = datetime(2026, 5, day, 12, tzinfo=UTC)
            db.add(CheckedMessage(user_id=user.id, created_at=when))

    stats = admin.get(URL, params={"start": "2026-05-02", "end": "2026-05-04"}).json()
    assert stats["by_type"] == {"PAN": 2, "PHONE": 1}
    assert stats["by_day"] == [
        {"day": "2026-05-02", "messages": 1, "items": 2},
        {"day": "2026-05-03", "messages": 1, "items": 0},
        {"day": "2026-05-04", "messages": 0, "items": 1},
    ]
    only_phones = {"start": "2026-05-01", "end": "2026-05-04", "type": "PHONE"}
    stats = admin.get(URL, params=only_phones).json()
    assert stats["by_type"] == {"PHONE": 1}
    assert [day["items"] for day in stats["by_day"]] == [0, 1, 0, 0]
    assert stats["messages_checked"] == 2  # a message has no type, so this filter leaves it alone


def test_a_day_starts_at_midnight_in_india(admin: TestClient, user: User) -> None:
    add_event(user, "PAN", datetime(2026, 5, 1, 18, 29, tzinfo=UTC))  # 23:59 in India
    add_event(user, "PAN", datetime(2026, 5, 1, 18, 30, tzinfo=UTC))  # midnight in India
    stats = admin.get(URL, params={"start": "2026-05-01", "end": "2026-05-02"}).json()
    assert [day["items"] for day in stats["by_day"]] == [1, 1]


def test_without_dates_it_is_the_last_30_days(admin: TestClient) -> None:
    stats = admin.get(URL).json()
    today = datetime.now(INDIA).date()
    assert (stats["start"], stats["end"]) == (str(today - timedelta(days=29)), str(today))
    assert len(stats["by_day"]) == 30


@pytest.mark.parametrize(
    "start, end, status",
    [
        ("2026-05-02", "2026-05-01", 422),
        ("2025-01-01", "2026-01-01", 200),  # 366 days
        ("2025-01-01", "2026-01-02", 422),
        ("yesterday", "2026-01-02", 422),
        (None, str(date.min), 200),
    ],
)
def test_strange_dates(admin: TestClient, start: str | None, end: str, status: int) -> None:
    params = {"start": start, "end": end} if start else {"end": end}
    assert admin.get(URL, params=params).status_code == status


def test_messages_from_before_this_phase_are_counted(admin: TestClient, user: User) -> None:
    config = Config(Path(__file__).parents[1] / "alembic.ini")
    command.downgrade(config, "0001")
    when = datetime(2026, 5, 1, 12, tzinfo=UTC)
    with open_session() as db:
        chat = Conversation(user_id=user.id, title="old")
        db.add(chat)
        db.flush()
        for role in ("user", "assistant"):
            message = Message(conversation_id=chat.id, role=role, masked_text="", created_at=when)
            db.add(message)
    command.upgrade(config, "head")
    stats = admin.get(URL, params={"start": "2026-05-01", "end": "2026-05-01"}).json()
    assert stats["messages_checked"] == 1
