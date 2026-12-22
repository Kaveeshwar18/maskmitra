"""The web API, tested through web requests. All data is fake."""

from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from app.api import mask as mask_api
from app.core import limits
from app.db.models import User
from app.detection import detect as detect_module
from app.main import app

PRIVATE = "ABCDE1234F"


def send(client: TestClient, text: str) -> Response:
    return client.post("/api/mask", json={"text": text})


def test_health() -> None:
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_mask_returns_the_masked_text_and_the_types(client: TestClient) -> None:
    response = send(client, "My PAN is ABCDE1234F, call 9876543210 or 9123456789")
    assert response.status_code == 200
    assert response.json() == {
        "masked_text": "My PAN is [PAN_1], call [PHONE_1] or [PHONE_2]",
        "types": ["PAN", "PHONE"],
    }


def test_nothing_is_remembered_between_requests(client: TestClient) -> None:
    assert send(client, "My PAN is ABCDE1234F").json()["masked_text"] == "My PAN is [PAN_1]"
    assert send(client, "My PAN is FGHIJ5678K").json()["masked_text"] == "My PAN is [PAN_1]"


def test_a_typed_label_is_not_listed_as_private_data(client: TestClient) -> None:
    answer = send(client, "What is [PAN_1]?").json()
    assert answer == {"masked_text": "What is [TEXT_1]?", "types": []}


def test_an_invisible_null_character_cannot_hide_a_number(client: TestClient) -> None:
    assert send(client, "call 98765\x0043210").json()["masked_text"] == "call [PHONE_1]"


def test_a_broken_detector_blocks_the_message_without_showing_it(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    def broken(text: str) -> list:
        raise ValueError(f"cannot read: {text}")

    monkeypatch.setattr(detect_module, "DETECTORS", (broken,))
    response = send(client, f"My PAN is {PRIVATE}")

    assert response.status_code == 500
    assert "blocked" in response.json()["detail"]
    assert PRIVATE not in response.text
    # The log says what broke and where, so it can be fixed, but not what was typed.
    assert "ValueError in test_api.py" in caplog.text
    assert PRIVATE not in caplog.text


def test_any_other_bug_does_not_show_the_message_either(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    def broken(text: str, vault: object) -> None:
        raise RuntimeError(f"unexpected: {text}")

    monkeypatch.setattr(mask_api, "mask", broken)
    response = send(client, f"My PAN is {PRIVATE}")

    assert response.status_code == 500
    assert "went wrong" in response.json()["detail"]
    assert PRIVATE not in response.text
    assert "RuntimeError in test_api.py" in caplog.text
    assert PRIVATE not in caplog.text


@pytest.mark.parametrize(
    "body, problem",
    [
        ('{"text": ""}', "at least 1 character"),
        ('{"text": "%s"}' % (PRIVATE * 501), "at most 5000 characters"),
        ('{"text": ["%s"]}' % PRIVATE, "valid string"),
        ('{"message": "%s"}' % PRIVATE, "Field required"),  # the wrong name
        ('{"text": "%s"' % PRIVATE, "JSON decode error"),  # the last } is missing
    ],
)
def test_a_bad_request_is_explained_without_repeating_it(
    client: TestClient, body: str, problem: str
) -> None:
    response = client.post(
        "/api/mask", content=body, headers={"content-type": "application/json"}
    )
    assert response.status_code == 422
    assert problem in response.json()["detail"][0]["msg"]
    assert PRIVATE not in response.text


def test_too_many_requests_by_one_user_are_refused(
    client: TestClient,
    browser: Callable[..., TestClient],
    new_user: Callable[[str], User],
    user: User,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    now = 600.0
    monkeypatch.setattr(limits, "time", lambda: now)
    for _ in range(120):
        assert send(client, "hello").status_code == 200
    assert send(client, "hello").status_code == 429

    same_user_elsewhere = browser(user, address="10.0.0.2")
    assert send(same_user_elsewhere, "hello").status_code == 429
    someone_else = browser(new_user("rahul@example.com"))
    assert send(someone_else, "hello").status_code == 200

    now += 60  # a minute later
    assert send(client, "hello").status_code == 200


def test_printing_a_request_does_not_show_the_message() -> None:
    assert PRIVATE not in repr(mask_api.MaskRequest(text=PRIVATE))


def test_errors_are_never_sent_to_a_monitoring_service(monkeypatch: pytest.MonkeyPatch) -> None:
    # Pretend that a hosting service has set up monitoring for the whole program.
    monkeypatch.setattr("opentelemetry.trace.get_tracer_provider", lambda: object())
    assert not app._native_telemetry.enabled()


def test_the_docs_page_lists_the_api() -> None:
    client = TestClient(app)
    assert client.get("/docs").status_code == 200
    assert "/api/mask" in client.get("/openapi.json").json()["paths"]
