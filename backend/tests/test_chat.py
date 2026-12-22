"""The chat, and the proof that the AI never receives a private value. All data is fake."""

import json
import re
import time
from concurrent.futures import ThreadPoolExecutor

import httpx
import pytest
from fastapi.testclient import TestClient

from app.api.chat import MAX_HISTORY, ChatRequest, ChatResponse, chat
from app.core import limits
from app.db import memory
from app.detection import detect as detect_module
from app.llm.base import LLM, SYSTEM_PROMPT, LLMError, Message
from app.llm.choose import get_llm
from app.llm.groq import MODEL, URL, GroqLLM
from app.main import app

client = TestClient(app)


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


def send(text: str, conversation_id: str | None = None) -> httpx.Response:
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


def test_no_private_value_ever_leaves_for_the_ai() -> None:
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
        response = send(message, conversation_id)
        assert response.status_code == 200
        conversation_id = response.json()["conversation_id"]

    everything = "\n".join(request.content.decode() for request in sent)
    assert "[AADHAAR_1]" in everything and "[REMOVED_PASSWORD]" in everything
    for value in private:
        assert value.lower() not in everything.lower()
        # The same value in another style, such as 9999-4105-7058, must not get through either.
        assert re.sub(r"[ -]", "", value).lower() not in re.sub(r"[ -]", "", everything).lower()


def test_a_broken_detector_means_the_ai_is_never_called(monkeypatch: pytest.MonkeyPatch) -> None:
    def broken(text: str) -> list:
        raise ValueError(text)

    monkeypatch.setattr(detect_module, "DETECTORS", (broken,))
    ai = RecordingAI()
    use(ai)
    assert send("My PAN is ABCDE1234F").status_code == 500
    assert ai.received == []


# --- Conversations ---------------------------------------------------------------------------


def test_the_reply_has_the_real_values_back() -> None:
    use(RecordingAI("We received PAN [PAN_1], but not [PAN_2]."))
    response = send("My PAN is ABCDE1234F").json()
    assert response["reply"] == "We received PAN ABCDE1234F, but not [PAN_2]."
    assert response["masked_text"] == "My PAN is [PAN_1]"
    assert response["types"] == ["PAN"]


def test_printing_a_chat_reply_does_not_show_real_values() -> None:
    response = chat(ChatRequest(text="My PAN is ABCDE1234F"), RecordingAI("It is [PAN_1]"))
    assert response.reply == "It is ABCDE1234F"
    assert "ABCDE1234F" not in repr(response)


def test_too_many_chat_messages_are_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(limits, "time", lambda: 600.0)  # everything happens in one minute
    assert [send("hello").status_code for _ in range(21)] == [200] * 20 + [429]


def test_the_ai_gets_the_earlier_messages_in_masked_form() -> None:
    ai = RecordingAI("Got [PHONE_1]")
    use(ai)
    conversation_id = send("My number is 98765 43210").json()["conversation_id"]
    send("Is 9876543210 still right?", conversation_id)
    assert ai.received[1] == [
        {"role": "user", "content": "My number is [PHONE_1]"},
        {"role": "assistant", "content": "Got [PHONE_1]"},
        {"role": "user", "content": "Is [PHONE_1] still right?"},
    ]


def test_one_conversation_cannot_reveal_the_values_of_another() -> None:
    use(RecordingAI("The value is [PAN_1]"))
    send("My PAN is ABCDE1234F")
    assert send("What is the PAN?").json()["reply"] == "The value is [PAN_1]"


def test_conversation_ids_cannot_be_guessed() -> None:
    ids = {memory.start_conversation() for _ in range(50)}
    assert len(ids) == 50
    assert all(len(conversation_id) >= 20 for conversation_id in ids)


def test_an_unknown_conversation_is_refused() -> None:
    ai = RecordingAI()
    use(ai)
    response = send("hello", "somebody-elses-id")
    assert response.status_code == 404
    assert "somebody-elses-id" not in response.text
    assert ai.received == []


def test_a_long_chat_sends_only_the_latest_messages() -> None:
    ai = RecordingAI()
    conversation_id = memory.start_conversation()
    for number in range(MAX_HISTORY):
        chat(ChatRequest(text=f"message {number}", conversation_id=conversation_id), ai)
    assert len(ai.received[-1]) == MAX_HISTORY + 1
    assert ai.received[-1][0]["role"] == "user"  # it never starts in the middle of an exchange


def test_the_oldest_conversation_is_forgotten_when_memory_is_full() -> None:
    first = memory.start_conversation()
    for _ in range(memory.MAX_CONVERSATIONS):
        memory.start_conversation()
    assert memory.find_conversation(first) is None


def test_two_messages_at_once_wait_for_each_other() -> None:
    class SlowAI:
        busy = False

        def reply(self, messages: list[Message]) -> str:
            assert not self.busy, "two messages of one conversation ran at the same time"
            self.busy = True
            time.sleep(0.02)
            self.busy = False
            return messages[-1]["content"]

    ai, conversation_id = SlowAI(), memory.start_conversation()
    numbers = [f"987654321{digit}" for digit in range(8)]

    def ask(number: str) -> ChatResponse:
        return chat(ChatRequest(text=number, conversation_id=conversation_id), ai)

    with ThreadPoolExecutor(8) as pool:
        assert [response.reply for response in pool.map(ask, numbers)] == numbers


# --- When the AI fails -----------------------------------------------------------------------


def test_a_failed_ai_gives_a_clear_error_and_leaves_no_half_message(
    caplog: pytest.LogCaptureFixture,
) -> None:
    ai = RecordingAI()
    use(ai)
    conversation_id = send("hello").json()["conversation_id"]

    sent: list[httpx.Request] = []
    use(groq_that_answers(403, {"error": {"message": "you said ABCDE1234F"}}, sent))
    failed = send("My PAN is ABCDE1234F", conversation_id)
    assert failed.status_code == 502
    assert "did not answer" in failed.json()["detail"]
    assert "error 403" in caplog.text and "VPN" in caplog.text  # tells the developer what to do
    assert "ABCDE1234F" not in failed.text + caplog.text

    use(ai)
    send("are you there?", conversation_id)
    assert [m["content"] for m in ai.received[-1]] == ["hello", "OK", "are you there?"]


@pytest.mark.parametrize(
    "status, body, problem",
    [
        (401, {}, "Check LLM_API_KEY"),
        (403, {}, "switch off any VPN"),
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
