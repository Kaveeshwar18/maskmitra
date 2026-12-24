"""The chat, and the proof that the AI never receives a private value. All data is fake."""

import json
import re
from collections.abc import Callable

import httpx
import pytest
from fastapi.testclient import TestClient

from app.api.chat import MAX_HISTORY, ChatRequest, chat
from app.core import limits
from app.db.models import User
from app.detection import detect as detect_module
from app.llm.base import LLM, SYSTEM_PROMPT, LLMError, Message
from app.llm.choose import get_llm
from app.llm.groq import MODEL, URL, GroqLLM
from app.main import app


class RecordingAI:
    """Keeps everything it receives, and always gives the same answer."""

    def __init__(self, answer: str = "OK") -> None:
        self.answer = answer
        self.received: list[list[Message]] = []

    def reply(self, messages: list[Message]) -> str:
        self.received.append(messages)
        return self.answer


def use(ai: LLM) -> None:
    app.dependency_overrides[get_llm] = lambda: ai


def send(client: TestClient, text: str, conversation_id: str | None = None) -> httpx.Response:
    return client.post("/api/chat", json={"text": text, "conversation_id": conversation_id})


def groq_that_answers(status: int, body: object, sent: list[httpx.Request]) -> GroqLLM:
    """The real Groq code, but the request is kept here instead of being sent."""

    def handle(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(status, json=body)

    return GroqLLM("test-key", transport=httpx.MockTransport(handle))


def answer(text: str) -> dict:
    return {"choices": [{"message": {"content": text}}]}


# --- The main promise -----------------------------------------------------------------------


def test_no_private_value_ever_leaves_for_the_ai(client: TestClient) -> None:
    """Looks at the exact text that would be sent to Groq, over a whole conversation."""
    key = "ghp_" + "a1B2" * 9
    private = [
        "9999 4105 7058",
        "ABCPE1234F",
        "98765 43210",
        "priya@example.com",
        "priya.fake@okaxis",
        "ABCD0123456",
        "Rocky@123",
        key,
    ]
    messages = [
        "My Aadhaar is 9999 4105 7058 and my PAN is ABCPE1234F.",
        "mera number 98765 43210 hai, email priya@example.com",
        "Pay priya.fake@okaxis, IFSC ABCD0123456",
        f"password is Rocky@123 and my key is {key}",
        "Is 9999-4105-7058 correct? And abcpe1234f? Call +919876543210.",
    ]
    sent: list[httpx.Request] = []
    use(groq_that_answers(200, answer("Noted, [PAN_1] and [PHONE_1]."), sent))

    conversation_id = None
    for message in messages:
        response = send(client, message, conversation_id)
        assert response.status_code == 200
        conversation_id = response.json()["conversation_id"]

    everything = "\n".join(request.content.decode() for request in sent)
    assert "[AADHAAR_1]" in everything and "[REMOVED_PASSWORD]" in everything
    for value in private:
        assert value.lower() not in everything.lower()
        # The same value in another style, such as 9999-4105-7058, must not get through either.
        assert re.sub(r"[ -]", "", value).lower() not in re.sub(r"[ -]", "", everything).lower()


def test_a_broken_detector_means_the_ai_is_never_called(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    def broken(text: str) -> list:
        raise ValueError(text)

    monkeypatch.setattr(detect_module, "DETECTORS", (broken,))
    ai = RecordingAI()
    use(ai)
    assert send(client, "My PAN is ABCDE1234F").status_code == 500
    assert ai.received == []


# --- Conversations ---------------------------------------------------------------------------


def test_the_reply_has_the_real_values_back(client: TestClient) -> None:
    use(RecordingAI("We received PAN [PAN_1], but not [PAN_2]."))
    response = send(client, "My PAN is ABCDE1234F").json()
    assert response["reply"] == "We received PAN ABCDE1234F, but not [PAN_2]."
    assert response["masked_text"] == "My PAN is [PAN_1]"
    assert response["types"] == ["PAN"]


def test_printing_a_chat_reply_does_not_show_real_values(user: User) -> None:
    response = chat(ChatRequest(text="My PAN is ABCDE1234F"), user, RecordingAI("It is [PAN_1]"))
    assert response.reply == "It is ABCDE1234F"
    assert "ABCDE1234F" not in repr(response)


def test_too_many_chat_messages_by_one_user_are_refused(
    client: TestClient,
    browser: Callable[..., TestClient],
    new_user: Callable[[str], User],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(limits, "time", lambda: 600.0)  # everything happens in one minute
    assert [send(client, "hello").status_code for _ in range(21)] == [200] * 20 + [429]
    assert send(browser(new_user("rahul@example.com")), "hello").status_code == 200


def test_the_ai_gets_the_earlier_messages_in_masked_form(client: TestClient) -> None:
    ai = RecordingAI("Got [PHONE_1]")
    use(ai)
    conversation_id = send(client, "My number is 98765 43210").json()["conversation_id"]
    send(client, "Is 9876543210 still right?", conversation_id)
    assert ai.received[1] == [
        {"role": "user", "content": "My number is [PHONE_1]"},
        {"role": "assistant", "content": "Got [PHONE_1]"},
        {"role": "user", "content": "Is [PHONE_1] still right?"},
    ]


def test_one_conversation_cannot_reveal_the_values_of_another(client: TestClient) -> None:
    use(RecordingAI("The value is [PAN_1]"))
    send(client, "My PAN is ABCDE1234F")
    assert send(client, "What is the PAN?").json()["reply"] == "The value is [PAN_1]"


def test_a_long_chat_sends_only_the_latest_messages(user: User) -> None:
    ai, conversation_id = RecordingAI(), None
    for number in range(MAX_HISTORY):
        request = ChatRequest(text=f"message {number}", conversation_id=conversation_id)
        conversation_id = chat(request, user, ai).conversation_id
    assert len(ai.received[-1]) == MAX_HISTORY + 1
    assert ai.received[-1][0]["role"] == "user"  # it never starts in the middle of an exchange
    assert ai.received[-1][-1]["content"] == f"message {MAX_HISTORY - 1}"


# --- When the AI fails -----------------------------------------------------------------------


def test_a_failed_ai_gives_a_clear_error_and_leaves_no_half_message(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    ai = RecordingAI()
    use(ai)
    conversation_id = send(client, "hello").json()["conversation_id"]

    sent: list[httpx.Request] = []
    use(groq_that_answers(403, {"error": {"message": "you said ABCDE1234F"}}, sent))
    failed = send(client, "My PAN is ABCDE1234F", conversation_id)
    assert failed.status_code == 502
    assert "did not answer" in failed.json()["detail"]
    assert "error 403" in caplog.text and "VPN" in caplog.text  # tells the developer what to do
    assert "ABCDE1234F" not in failed.text + caplog.text

    use(ai)
    send(client, "are you there?", conversation_id)
    assert [m["content"] for m in ai.received[-1]] == ["hello", "OK", "are you there?"]


@pytest.mark.parametrize(
    "status, body, problem",
    [
        (401, {}, "Check LLM_API_KEY"),
        (403, {}, "switch off any VPN"),
        (413, {}, "start a new one"),
        (429, {}, "wait a little"),
        (500, {}, "error 500"),
        (200, {"surprise": 1}, "unexpected form"),
        (200, answer(""), "empty answer"),
    ],
)
def test_every_groq_problem_is_explained_in_our_own_words(
    status: int, body: object, problem: str
) -> None:
    with pytest.raises(LLMError, match=problem):
        groq_that_answers(status, body, []).reply([{"role": "user", "content": "hello"}])


@pytest.mark.parametrize("label", ["[AADHAAR_1]", "[AADHAR_1]", "[AADHAHRA_1]"])
def test_a_misspelled_aadhaar_label_still_brings_the_number_back(
    client: TestClient, label: str
) -> None:
    """The real AI wrote all three, and the user saw a wrong label instead of the number."""
    use(groq_that_answers(200, answer(f"Your number is {label}."), []))
    reply = send(client, "My Aadhaar is 9999 4105 7058").json()["reply"]
    assert reply == "Your number is 9999 4105 7058."


def test_no_connection_to_groq_is_explained() -> None:
    def no_network(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("could not connect")

    with pytest.raises(LLMError, match="could not be reached"):
        GroqLLM("test-key", httpx.MockTransport(no_network)).reply([])


def test_the_groq_request_follows_the_documentation() -> None:
    sent: list[httpx.Request] = []
    question: Message = {"role": "user", "content": "hello"}
    assert groq_that_answers(200, answer("hi"), sent).reply([question]) == "hi"

    body = json.loads(sent[0].content)
    assert str(sent[0].url) == URL
    assert sent[0].headers["authorization"] == "Bearer test-key"
    assert body["model"] == MODEL
    assert body["messages"] == [{"role": "system", "content": SYSTEM_PROMPT}, question]
