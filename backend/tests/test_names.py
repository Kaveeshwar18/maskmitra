"""Names and addresses, found by the trained model. All data is fake.

The model is not perfect, so these tests use clear sentences. ml/results.json has its real scores.
"""

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.detection import names
from app.detection.base import Match
from app.detection.detect import detect
from app.main import app
from app.masking.mask import mask, restore
from app.masking.vault import Vault

sys.path += [str(Path(__file__).parents[2] / "ml" / "train")]


@pytest.mark.parametrize(
    "text, masked",
    [
        ("My name is Priya Sharma.", "My name is [NAME_1]."),
        ("mera naam rahul verma hai", "mera naam [NAME_1] hai"),
        ("Please deliver it to Flat 302, Sai Residency, Koramangala, Bengaluru 560034.",
         "Please deliver it to [ADDRESS_1]."),
        ("How do I apply for a passport in Pune?", "How do I apply for a passport in Pune?"),
        ("mujhe 5000 rupaye ka loan chahiye", "mujhe 5000 rupaye ka loan chahiye"),
    ],
)  # fmt: skip
def test_clear_sentences(text: str, masked: str) -> None:
    vault = Vault()
    assert mask(text, vault)[0] == masked
    assert restore(masked, vault) == text


def test_a_name_keeps_its_label_in_any_writing() -> None:
    vault = Vault()
    assert mask("My name is Priya Sharma.", vault)[0] == "My name is [NAME_1]."
    assert mask("PRIYA  sharma called again", vault)[0] == "[NAME_1] called again"


@pytest.mark.parametrize("text", ["Make it shorter and more polite.", "and more"])
def test_an_everyday_word_is_not_taken_for_a_surname(text: str) -> None:
    """More is a surname. After "more" was hidden, the AI signed a letter with it."""
    assert mask(text, Vault())[0] == text
    assert mask("Tell Sunil More that I am late.", Vault())[0] == "Tell [NAME_1] that I am late."


def found(data_type: str, text: str, part: str, confidence: float = 1.0) -> Match:
    start = text.index(part)
    return Match(data_type, start, start + len(part), confidence, names.DETECTOR)


def pretend_the_model_finds(monkeypatch: pytest.MonkeyPatch, data_type: str, part: str) -> None:
    monkeypatch.setattr(
        names, "find_all", lambda model, text: [found(data_type, text, part)] if part in text else []
    )


def test_a_password_is_never_stored_as_a_name(monkeypatch: pytest.MonkeyPatch) -> None:
    pretend_the_model_finds(monkeypatch, "NAME", "Rocky@123")
    vault = Vault()
    assert mask("password is Rocky@123", vault)[0] == "password is [REMOVED_PASSWORD]"
    assert "Rocky" not in str(vars(vault))


def test_a_known_name_does_not_damage_labels(monkeypatch: pytest.MonkeyPatch) -> None:
    pretend_the_model_finds(monkeypatch, "NAME", "Pan")
    vault = Vault()
    mask("I am Pan", vault)
    text = "Call pan about ABCPE1234F, password is Rocky@123"
    assert mask(text, vault)[0] == "Call [NAME_1] about [PAN_1], password is [REMOVED_PASSWORD]"


def test_names_in_hindi_letters_do_not_share_a_label() -> None:
    vault = Vault()
    assert vault.label_for("NAME", "प्रिया") == "[NAME_1]"
    assert vault.label_for("NAME", "राहुल") == "[NAME_2]"


def test_the_confidence_can_be_changed(monkeypatch: pytest.MonkeyPatch) -> None:
    text = "I met Asha"
    monkeypatch.setattr(names, "find_all", lambda model, text: [found("NAME", text, "Asha", 0.6)])
    for setting, hidden in [("", True), ("0.5", True), ("0.6", True), ("0.7", False)]:
        monkeypatch.setenv("NAME_CONFIDENCE", setting)
        assert bool(detect(text)) is hidden


@pytest.mark.parametrize("wrong", ["0", "-1", "50", "high"])
def test_a_wrong_confidence_stops_the_app_at_the_start(
    monkeypatch: pytest.MonkeyPatch, database: None, wrong: str
) -> None:
    monkeypatch.setenv("NAME_CONFIDENCE", wrong)
    with pytest.raises(ValueError):
        with TestClient(app):
            pass


def test_confidence_is_between_0_and_1_and_matches_are_inside_the_text() -> None:
    text = "Hi, I am Rahul Verma. Flat 12, Lake View Road, Pune.\n\nmera dost amit bhi aayega 😀"
    matches = names.find_all(names.load_model(), text)
    assert matches
    assert all(0 < m.confidence <= 1 and 0 <= m.start < m.end <= len(text) for m in matches)
    assert names.find_all(names.load_model(), "") == []


def test_practice_and_test_sentences_share_no_words_and_no_patterns() -> None:
    """If they did, the model could remember instead of understanding (data leakage)."""
    import words
    from sentences import divide

    lists = [value for name, value in vars(words).items() if name.isupper()]
    lists = [items for items in lists if len(items) > 25]  # tiny lists such as "ji, sir" are shared
    assert len(lists) >= 12
    for items in lists:
        parts = [set(divide(items, group)) for group in ("train", "validation", "test")]
        assert all(parts)
        assert not (parts[0] & parts[1] or parts[0] & parts[2] or parts[1] & parts[2])
