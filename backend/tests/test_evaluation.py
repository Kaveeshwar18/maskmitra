"""The second exam: are the messages fair, and is the counting right? All data is fake."""

import sys
from collections import Counter
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path += [str(Path(__file__).parents[2] / "ml" / "evaluate")]

import answers
import check_messages
import messages
from compare import names_by_training
from measure import Result, false_alarms, leaks, merge, ordinary_text_hidden, score_type
from messages import MARK, load, problems, read_marks, save

from app.llm.base import LLMError

# --- The messages ------------------------------------------------------------------------------


def test_the_exam_has_the_promised_messages() -> None:
    exam = load()
    assert [message["id"] for message in exam] == list(range(1, 291))
    assert len({message["message"] for message in exam}) == 290
    styles = Counter(message["style"] for message in exam)
    languages = Counter(message["language"] for message in exam)
    assert min(styles["misspelled"], styles["odd spacing"]) >= 19
    assert min(languages["english"], languages["hinglish"]) >= 100
    kinds = [{kind for kind, _ in MARK.findall(message["message"])} for message in exam]
    assert sum(found <= {"PLACE"} for found in kinds) >= 50  # nothing private in them


def test_the_exam_shares_no_sentence_with_the_training() -> None:
    assert {m["id"]: found for m in load() if (found := problems(m["message"]))} == {}


@pytest.mark.parametrize(
    "message, problem",
    [
        ("so mera naam [NAME Zed] hai", "mera naam {name} hai"),
        ("call [PHNE 98765 43210]", "unknown mark"),
    ],
)
def test_a_message_that_is_not_allowed_is_noticed(message: str, problem: str) -> None:
    assert problem in " ".join(problems(message))


def test_marks_become_positions() -> None:
    text, spans = read_marks("hi [NAME Zed], key [API_KEY ab~~cd]!")
    assert text == "hi Zed, key abcd!"
    assert [(text[start:end], kind) for start, end, kind in spans] == [
        ("Zed", "NAME"),
        ("abcd", "API_KEY"),
    ]


# --- The counting ------------------------------------------------------------------------------


def result(marked: str, *found: tuple[str, str]) -> Result:
    """found: the text that a system hid, and what it took it for."""
    text, answers = read_marks(marked)
    spans = [(text.index(part), text.index(part) + len(part), kind) for part, kind in found]
    return Result(text, answers, spans)


def test_half_a_number_counts_as_half() -> None:
    half = result("call [PHONE 98765 43210] now", ("98765", "PHONE"))
    score = score_type([half], "PHONE")
    assert (score["recall"], score["precision"], round(score["f1"], 2)) == (0.5, 1.0, 0.67)

    too_much = result("call [PHONE 98765 43210] now", ("call 98765 43210 now", "PHONE"))
    score = score_type([too_much], "PHONE")
    assert (score["recall"], round(score["precision"], 2)) == (1.0, 0.59)  # 10 of 17


def test_every_item_counts_the_same_whether_long_or_short() -> None:
    long = result("[ADDRESS 12 Very Long Lane, Behind The Old Mill, Satna]")
    short = result("[ADDRESS 5 A Lane]", ("5 A Lane", "ADDRESS"))
    assert score_type([long, short], "ADDRESS")["recall"] == 0.5


def test_the_wrong_type_is_wrong_but_not_a_leak() -> None:
    confused = result("[AADHAAR 9999 1111 2222]", ("9999 1111 2222", "PHONE"))
    assert score_type([confused], "AADHAAR")["recall"] == 0
    assert score_type([confused], "PHONE")["precision"] == 0
    assert leaks([confused])["messages_with_a_leak"] == 0
    assert false_alarms([confused])["wrong_detections"] == 0


def test_leaks_are_counted_per_message() -> None:
    clean = result("[NAME Zed] [NAME Yan]", ("Zed", "NAME"), ("Yan", "NAME"))
    partly = result("[NAME Zed] [NAME Yan]", ("Ze", "NAME"), ("Yan", "NAME"))
    completely = result("[NAME Zed] [NAME Yan]", ("Zed", "DATE_TIME"))
    nothing_private = result("hello [PLACE Pune]")
    count = leaks([clean, partly, completely, nothing_private])
    assert count["messages_with_private_data"] == 3
    assert count["messages_with_a_leak"] == 2
    assert count["messages_with_a_completely_visible_item"] == 1


def test_a_place_alone_is_neutral_as_an_address_but_wrong_as_a_person() -> None:
    as_address = result("rain in [PLACE Pune]", ("Pune", "ADDRESS"))
    as_person = result("rain in [PLACE Pune]", ("Pune", "NAME"))
    assert false_alarms([as_address])["wrong_detections"] == 0
    assert score_type([as_address], "ADDRESS")["finds"] == 0
    assert false_alarms([as_person])["wrong_detections"] == 1


def test_other_private_numbers_are_neutral() -> None:
    account = result("a/c [OTHER 9876543210]", ("9876543210", "PHONE"))
    assert false_alarms([account]) == {
        "wrong_detections": 0,
        "messages_without_private_data": 0,  # and not an example of a harmless message either
        "of_these_with_a_wrong_detection": 0,
        "share": 0.0,
    }


def test_types_that_we_do_not_have_are_not_called_wrong() -> None:
    date = result("meet on 4 May", ("4 May", "DATE_TIME"))
    assert false_alarms([date])["wrong_detections"] == 0
    assert ordinary_text_hidden([date]) == 0.4  # but the text is gone: 4 of 10 letters


def test_overlapping_finds_count_once() -> None:
    assert merge([(5, 9, "NAME"), (0, 6, "NAME"), (5, 9, "PHONE"), (9, 12, "NAME")]) == [
        (0, 9, "NAME"),
        (9, 12, "NAME"),
        (5, 9, "PHONE"),
    ]


def test_leaks_can_be_counted_for_some_types_only() -> None:
    message = result("[NAME Zed] pays [UPI zed@ybl]", ("Zed", "NAME"))
    assert leaks([message])["messages_with_a_leak"] == 1
    assert leaks([message], ("NAME", "PHONE"))["messages_with_a_leak"] == 0


def test_names_are_split_by_how_much_the_training_had() -> None:
    known = result("[NAME Priya Sharma]", ("Priya Sharma", "NAME"))
    partly = result("[NAME Priya Zyqor]", ("Priya", "NAME"))
    new = result("[NAME Zyqor]")
    groups = names_by_training([known, partly, new])
    assert groups["every word"] == {"names": 1, "recall": 1.0}
    assert groups["some words"] == {"names": 1, "recall": 0.5}
    assert groups["no word"] == {"names": 1, "recall": 0.0}


# --- The two parts for a person ----------------------------------------------------------------


def test_checking_by_hand_saves_every_click(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(messages, "FILE", tmp_path / "messages.jsonl")
    monkeypatch.setattr(check_messages, "GOAL", 2)
    texts = ["hello", "hi Zed, key [API_KEY ab~~cd]", "not part of the check"]
    save([{"id": i, "checked": False, "message": text} for i, text in enumerate(texts, 1)])
    page = TestClient(check_messages.app)
    assert "Check the messages" in page.get("/").text
    assert [message["id"] for message in page.get("/messages").json()] == [1, 2]
    assert page.get("/messages").json()[1]["pieces"] == [
        {"text": "hi Zed, key "},
        {"text": "abcd", "type": "API_KEY"},
        {"text": ""},
    ]

    assert page.post("/messages/1", json={}).json()["checked"]
    assert [message["checked"] for message in load()] == [True, False, False]

    for bad, reason in [("hi [NAM Zed]", "unknown mark"), (" ", "empty")]:
        refused = page.post("/messages/2", json={"corrected": bad})
        assert refused.status_code == 422 and reason in refused.json()["detail"]
    assert load()[1] == {"id": 2, "checked": False, "message": texts[1]}  # nothing was saved

    corrected = "hi [NAME Zed], key [API_KEY ab~~cd]"
    assert page.post("/messages/2", json={"corrected": corrected}).json()["changed"]
    assert load()[1] == {"id": 2, "checked": True, "message": corrected, "changed": True}
    assert "changed" not in load()[0]
    assert page.post("/messages/3", json={}).status_code == 404


class NotingAI:
    """Repeats the question, and fails the first time, as a busy AI would."""

    def __init__(self) -> None:
        self.received: list[str] = []

    def reply(self, messages: list[dict]) -> str:
        self.received.append(messages[-1]["content"])
        if len(self.received) == 1:
            raise LLMError("Please wait a little.")
        return messages[-1]["content"]


def test_the_ai_gets_each_question_masked_and_unmasked() -> None:
    ai, pauses = NotingAI(), []
    item = answers.ask_twice("call 98765 43210", ai, pauses.append)
    assert ai.received == ["call [PHONE_1]", "call [PHONE_1]", "call 98765 43210"]
    assert item["answer_after_masking"] == "call 98765 43210"
    assert pauses == [20]


@pytest.mark.parametrize("masked_first", [True, False])
def test_points_go_to_the_right_answer(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, masked_first: bool
) -> None:
    monkeypatch.setattr(answers, "ANSWERS", tmp_path / "answers.json")
    item = {
        "question": "?",
        "answer_after_masking": "after",
        "answer_without_masking": "without",
        "masked_one_is_first": masked_first,
    }
    given = iter(["9", "2", "5"])  # 9 is refused, then A gets 2 and B gets 5
    answers.score([item], lambda question: next(given))
    expected = (2, 5) if masked_first else (5, 2)
    assert (item["points_after_masking"], item["points_without_masking"]) == expected
