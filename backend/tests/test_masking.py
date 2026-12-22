"""Masking, restoring and the vault. All data is fake."""

import traceback

import pytest

from app.detection import detect as detect_module
from app.masking.mask import MaskingError, mask, restore
from app.masking.vault import Vault


def test_example_from_the_spec() -> None:
    assert mask("My PAN is ABCDE1234F", Vault())[0] == "My PAN is [PAN_1]"


@pytest.mark.parametrize(
    "text, masked",
    [
        ("Call +91 98765 43210 or 9123456789", "Call [PHONE_1] or [PHONE_2]"),
        ("mera aadhar 9999 4105 7058 hai", "mera aadhar [AADHAAR_1] hai"),
        (
            "Pay priya.fake@okaxis, IFSC ABCD0123456, bill to priya@example.com.",
            "Pay [UPI_1], IFSC [IFSC_1], bill to [EMAIL_1].",
        ),
        ("Nothing private here", "Nothing private here"),
        ("", ""),
    ],
)
def test_masking_then_restoring_gives_the_original(text: str, masked: str) -> None:
    vault = Vault()
    assert mask(text, vault)[0] == masked
    assert restore(masked, vault) == text


@pytest.mark.parametrize("invisible", "\0\u00ad\u200b\u200c\u200d\u200e\u202a\u2060\ufeff")
def test_invisible_characters_cannot_hide_anything(invisible: str) -> None:
    values = ["98765 43210", "9999 4105 7058", "ABCPE1234F", "a.b@example.com", "asha@okaxis"]
    text = " , ".join(values + ["ABCD0123456", "ghp_" + "a1B2" * 9])
    expected = mask(text, Vault())[0]
    assert expected.count("[") == 7
    # An invisible character after every single character, not just at one lucky place.
    assert mask("".join(c + invisible for c in text), Vault())[0] == expected


@pytest.mark.parametrize("space", "\u00a0\u2007\u2009\u202f")
def test_rare_spaces_inside_a_number_are_normal_gaps(space: str) -> None:
    assert mask(f"call 98765{space}43210", Vault())[0] == "call [PHONE_1]"


def test_hindi_words_and_emojis_keep_their_shape() -> None:
    text = "\u0915\u094d\u200d\u0937 \u0930\u094d\u200c\u0915 \U0001f468\u200d\U0001f469\u200d\U0001f467"
    assert mask(text, Vault())[0] == text


def test_one_value_in_two_styles_comes_back_in_the_first_style() -> None:
    vault = Vault()
    masked, _ = mask("98765 43210 is the same as 9876543210", vault)
    assert masked == "[PHONE_1] is the same as [PHONE_1]"  # they share a label, as they should
    assert restore(masked, vault) == "98765 43210 is the same as 98765 43210"


def test_secrets_are_removed_and_never_stored() -> None:
    vault = Vault()
    key = "ghp_" + "a1B2" * 9
    masked, _ = mask(f"password is Rocky@123 and token {key}", vault)
    assert masked == "password is [REMOVED_PASSWORD] and token [REMOVED_API_KEY]"
    assert restore(masked, vault) == masked
    assert "Rocky@123" not in str(vars(vault))
    assert key not in str(vars(vault))


def test_a_password_that_looks_like_a_phone_number_is_not_stored() -> None:
    vault = Vault()
    assert mask("wifi password is 9876543210", vault)[0] == "wifi password is [REMOVED_PASSWORD]"
    assert "9876543210" not in str(vars(vault))


def test_same_value_keeps_its_label_for_the_whole_conversation() -> None:
    vault = Vault()
    assert mask("98765 43210", vault)[0] == "[PHONE_1]"
    assert mask("9123456789 or +91-9876543210", vault)[0] == "[PHONE_2] or [PHONE_1]"


def test_similar_emails_do_not_share_a_label() -> None:
    assert mask("a.b@example.com ab@example.com", Vault())[0] == "[EMAIL_1] [EMAIL_2]"


def test_mistyped_aadhaar_stays_hidden_in_later_messages() -> None:
    vault = Vault()
    mask("my aadhaar is 9999 4105 7059", vault)
    assert mask("I checked 9999-4105-7059 again", vault)[0] == "I checked [AADHAAR_1] again"
    assert mask("9999-4105-7059है", vault)[0] == "[AADHAAR_1]है"  # glued to a Hindi word
    assert mask("parcel 1999941057059", vault)[0] == "parcel 1999941057059"  # a longer number


def test_typed_label_never_reveals_a_stored_value() -> None:
    vault = Vault()
    mask("My PAN is ABCDE1234F", vault)
    masked, _ = mask("What is [PAN_1]?", vault)
    assert masked == "What is [TEXT_1]?"
    assert restore(masked, vault) == "What is [PAN_1]?"
    assert mask("ABCDE1234F", vault)[0] == "[PAN_1]"  # the real label still works afterwards


def test_restoring_an_ai_reply() -> None:
    vault = Vault()
    mask("Her PAN is ABCDE1234F", vault)
    reply = "We received your PAN [PAN_1], but not [PAN_2]."
    assert restore(reply, vault) == "We received your PAN ABCDE1234F, but not [PAN_2]."


def test_another_conversation_cannot_restore_my_values() -> None:
    masked, _ = mask("My PAN is ABCDE1234F", Vault())
    assert restore(masked, Vault()) == masked


def test_a_broken_detector_blocks_the_message_without_showing_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def broken(text: str) -> list:
        raise ValueError(f"cannot read: {text}")

    monkeypatch.setattr(detect_module, "DETECTORS", (broken,))
    private_text = "My PAN is ABCDE1234F"
    with pytest.raises(MaskingError) as caught:
        mask(private_text, Vault())
    full_error = "".join(traceback.format_exception(caught.value))
    assert "blocked" in str(caught.value)
    assert "ABCDE1234F" not in full_error


def test_printing_results_never_shows_private_values() -> None:
    vault = Vault()
    _, matches = mask("My PAN is ABCDE1234F", vault)
    assert "ABCDE1234F" not in f"{matches} {vault!r} {vault}"
