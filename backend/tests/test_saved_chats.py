"""Saved chats: only their owner can reach them, and the database holds no readable value.

All data is fake.
"""

import re
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from uuid import uuid4

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select, text
from sqlalchemy.exc import DBAPIError

from app.core.settings import SettingsError
from app.db import conversations, engine
from app.db.engine import check_database, database_url, get_engine, open_session
from app.db.models import Base, Conversation, DetectionEvent, Message, User, VaultEntry
from app.llm import base as llm
from app.llm.choose import get_llm
from app.main import app

API_KEY = "ghp_" + "a1B2" * 9
PRIVATE = [
    "9999 4105 7058",
    "ABCPE1234F",
    "98765 43210",
    "asha@example.com",
    "asha.fake@okaxis",
    "ABCD0123456",
    "Rocky@123",
    API_KEY,
]
MESSAGES = [
    "My Aadhaar is 9999 4105 7058 and my PAN is ABCPE1234F.",
    "mera number 98765 43210 hai, email asha@example.com",
    "Pay asha.fake@okaxis, IFSC ABCD0123456",
    f"password is Rocky@123 and my key is {API_KEY}",
    "Is 9999-4105-7058 correct? And abcpe1234f? Call +919876543210. What is [PAN_1]?",
]


@pytest.fixture
def stranger(browser: Callable[..., TestClient], new_user: Callable[[str], User]) -> TestClient:
    return browser(new_user("rahul@example.com"))


def send(client: TestClient, message: str, conversation_id: str | None = None) -> str:
    """Send a message to the fake AI, which repeats it, and return the conversation's ID."""
    body = {"text": message, "conversation_id": conversation_id}
    response = client.post("/api/chat", json=body)
    assert response.status_code == 200
    return response.json()["conversation_id"]


def full_chat(client: TestClient) -> str:
    conversation_id = None
    for message in MESSAGES:
        conversation_id = send(client, message, conversation_id)
    return conversation_id


def count(table: type[Base]) -> int:
    with open_session() as db:
        return db.scalar(select(func.count()).select_from(table))


# --- Promise 1: user A cannot open user B's conversation ---------------------------------------


def test_a_stranger_cannot_open_continue_or_delete_my_chat(
    client: TestClient, stranger: TestClient
) -> None:
    mine = send(client, "My PAN is ABCDE1234F")

    class NeverAsked:
        def reply(self, messages: list[llm.Message]) -> str:
            raise AssertionError("the AI must not be called")

    app.dependency_overrides[get_llm] = NeverAsked
    for conversation_id in (mine, str(uuid4())):  # not mine and not there look the same
        address = f"/api/conversations/{conversation_id}"
        answers = [
            stranger.get(address),
            stranger.delete(address),
            stranger.post(
                "/api/chat", json={"text": "What is [PAN_1]?", "conversation_id": conversation_id}
            ),
        ]
        assert [answer.status_code for answer in answers] == [404, 404, 404]
        assert {answer.text for answer in answers} == {
            '{"detail":"This chat was not found. It may have been deleted."}'
        }
    assert stranger.get("/api/conversations").json() == []

    saved = client.get(f"/api/conversations/{mine}").json()
    assert [message["text"] for message in saved][0] == "My PAN is ABCDE1234F"
    assert len(saved) == 2


# --- Promise 2: the database contains no plain private values ----------------------------------


def test_the_database_contains_no_plain_private_value(client: TestClient) -> None:
    """Reads every column of every table, the way a thief with a copy of the database would."""
    full_chat(client)
    with get_engine().connect() as connection:
        tables = connection.scalars(
            text("SELECT tablename FROM pg_tables WHERE schemaname = 'public'")
        ).all()
        rows = [row for t in tables for row in connection.scalars(text(f"SELECT t::text FROM {t} t"))]
    everything = "\n".join(rows)
    assert {"users", "messages", "vault_entries", "detection_events"} <= set(tables)
    assert "[AADHAAR_1]" in everything and "[REMOVED_PASSWORD]" in everything

    def bare(value: str) -> str:
        return re.sub(r"[ -]", "", value).lower()  # finds other ways of writing it, too

    for value in PRIVATE:
        assert bare(value) not in bare(everything)


def test_the_stored_values_are_really_there_but_encrypted(client: TestClient) -> None:
    conversation_id = full_chat(client)
    saved = client.get(f"/api/conversations/{conversation_id}")
    assert saved.headers["cache-control"] == "no-store"
    typed = [message["text"] for message in saved.json() if message["role"] == "user"]
    assert typed[:3] == MESSAGES[:3]
    assert typed[3] == "password is [REMOVED_PASSWORD] and my key is [REMOVED_API_KEY]"
    # A value typed in several styles comes back in the first one.
    assert typed[4] == (
        "Is 9999 4105 7058 correct? And ABCPE1234F? Call 98765 43210. What is [PAN_1]?"
    )
    with open_session() as db:
        types = db.scalars(select(VaultEntry.data_type)).all()
    assert sorted(types) == ["AADHAAR", "EMAIL", "IFSC", "PAN", "PHONE", "TEXT", "UPI"]


def test_the_same_value_in_two_chats_cannot_be_linked(client: TestClient) -> None:
    send(client, "call 98765 43210")
    send(client, "call 98765 43210")
    with open_session() as db:
        entries = db.scalars(select(VaultEntry)).all()
    assert len(entries) == len({entry.value_hash for entry in entries}) == 2
    assert len({entry.encrypted_value for entry in entries}) == 2


def test_a_database_error_does_not_show_the_message(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    # PostgreSQL refuses null characters, so this makes saving the real value fail.
    monkeypatch.setattr(conversations, "encrypt", lambda value: f"\0{value}")
    response = client.post("/api/chat", json={"text": "My PAN is ABCDE1234F"})
    assert response.status_code == 500
    assert "ABCDE1234F" not in response.text + caplog.text
    assert count(Conversation) == count(Message) == 0  # nothing is half saved

    with pytest.raises(DBAPIError) as caught, open_session() as db:
        db.execute(select(User).where(User.email == "\0ABCDE1234F"))
    assert "ABCDE1234F" not in str(caught.value)


# --- Saved chats -------------------------------------------------------------------------------


def test_labels_continue_when_a_chat_is_continued(client: TestClient) -> None:
    conversation_id = send(client, "call 98765 43210")
    body = {"text": "9123456789 or +91-9876543210", "conversation_id": conversation_id}
    answer = client.post("/api/chat", json=body).json()
    assert answer["masked_text"] == "[PHONE_2] or [PHONE_1]"
    saved = client.get(f"/api/conversations/{conversation_id}").json()
    assert [message["role"] for message in saved] == ["user", "assistant"] * 2
    assert saved[0]["masked_text"] == "call [PHONE_1]"
    assert saved[2]["masked_text"] == "[PHONE_2] or [PHONE_1]"


def test_the_list_is_newest_first_with_short_masked_titles(client: TestClient) -> None:
    first = send(client, "My PAN\n is  ABCDE1234F")
    second = send(client, "word " * 100)
    saved = client.get("/api/conversations").json()
    assert [chat["id"] for chat in saved] == [second, first]
    assert saved[1]["title"] == "My PAN is [PAN_1]"
    assert len(saved[0]["title"]) == 80


def test_deleting_a_chat_deletes_its_messages_and_values(client: TestClient) -> None:
    gone = send(client, "My PAN is ABCDE1234F")
    kept = send(client, "call 98765 43210")
    assert client.delete(f"/api/conversations/{gone}").status_code == 204
    assert client.get(f"/api/conversations/{gone}").status_code == 404
    assert [chat["id"] for chat in client.get("/api/conversations").json()] == [kept]
    assert (count(Conversation), count(Message), count(VaultEntry)) == (1, 2, 1)


def test_a_failed_ai_saves_nothing(client: TestClient) -> None:
    class BrokenAI:
        def reply(self, messages: list[llm.Message]) -> str:
            raise llm.LLMError("no answer")

    app.dependency_overrides[get_llm] = BrokenAI
    assert client.post("/api/chat", json={"text": "My PAN is ABCDE1234F"}).status_code == 502
    tables = (Conversation, Message, VaultEntry, DetectionEvent)
    assert [count(table) for table in tables] == [0, 0, 0, 0]


def test_a_chat_deleted_while_waiting_for_the_ai_stays_deleted(client: TestClient) -> None:
    conversation_id = send(client, "hello")

    class SlowAI:
        def reply(self, messages: list[llm.Message]) -> str:
            client.delete(f"/api/conversations/{conversation_id}")
            return "too late"

    app.dependency_overrides[get_llm] = SlowAI
    body = {"text": "My PAN is ABCDE1234F", "conversation_id": conversation_id}
    assert client.post("/api/chat", json=body).status_code == 404
    assert count(Message) == count(VaultEntry) == 0


def test_two_messages_at_once_never_share_a_label(client: TestClient) -> None:
    conversation_id = send(client, "hello")
    both_are_waiting = Barrier(2, timeout=10)

    class SlowAI:
        def reply(self, messages: list[llm.Message]) -> str:
            both_are_waiting.wait()
            return messages[-1]["content"]

    app.dependency_overrides[get_llm] = SlowAI

    def ask(number: str) -> tuple[int, str | None]:
        body = {"text": number, "conversation_id": conversation_id}
        response = client.post("/api/chat", json=body)
        return response.status_code, response.json().get("reply")

    numbers = ["98765 43210", "91234 56789"]
    with ThreadPoolExecutor(2) as pool:
        answers = list(pool.map(ask, numbers))
    # Both became [PHONE_1], so only one may be saved. The other one can be sent again.
    assert sorted(status for status, _ in answers) == [200, 409]
    winner = numbers[[status for status, _ in answers].index(200)]
    assert (200, winner) in answers
    saved = client.get(f"/api/conversations/{conversation_id}").json()
    assert [message["text"] for message in saved] == ["hello", saved[1]["text"], winner, winner]


def test_saving_waits_for_its_turn(client: TestClient) -> None:
    conversation_id = send(client, "hello")
    with ThreadPoolExecutor(1) as pool:
        with open_session() as db:  # somebody else is working on this chat
            chat = select(Conversation).where(Conversation.id == conversation_id)
            db.scalar(chat.with_for_update(read=True, key_share=True))
            saving = pool.submit(send, client, "second", conversation_id)
            with pytest.raises(TimeoutError):
                saving.result(timeout=0.5)
        assert saving.result(timeout=5) == conversation_id


def test_events_say_what_was_found_but_not_the_value(client: TestClient, user: User) -> None:
    send(client, "My PAN is ABCDE1234F, password is Rocky@123. What is [PAN_1]?")
    with open_session() as db:
        events = db.scalars(select(DetectionEvent).order_by(DetectionEvent.id)).all()
    assert [event.data_type for event in events] == ["PAN", "PASSWORD"]  # no typed label
    assert all(event.user_id == user.id and event.detector for event in events)
    assert all(0 < event.confidence <= 1 for event in events)


# --- Tables and starting the app ---------------------------------------------------------------


def test_the_migrations_match_the_models_and_can_be_undone(database: None) -> None:
    with get_engine().connect() as connection:
        assert compare_metadata(MigrationContext.configure(connection), Base.metadata) == []
    config = Config(Path(__file__).parents[1] / "alembic.ini")
    command.downgrade(config, "base")
    with pytest.raises(SettingsError, match="alembic upgrade head"):
        check_database()
    command.upgrade(config, "head")
    check_database()


def test_the_app_starts_when_everything_is_set_up(database: None) -> None:
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200


@pytest.mark.parametrize("key, problem", [("", "is empty"), ("short", "too short")])
def test_the_app_does_not_start_without_a_good_key(
    monkeypatch: pytest.MonkeyPatch, key: str, problem: str
) -> None:
    monkeypatch.setenv("ENCRYPTION_KEY", key)
    with pytest.raises(SettingsError, match=problem):
        with TestClient(app):
            pass


def test_a_database_that_is_off_is_explained(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("POSTGRES_PASSWORD", "not-to-be-shown")
    nobody_there = create_engine(database_url().set(port=1))
    monkeypatch.setattr(engine, "get_engine", lambda: nobody_there)
    with pytest.raises(SettingsError, match="docker compose up -d --wait") as caught:
        check_database()
    assert "not-to-be-shown" not in str(caught.value)
