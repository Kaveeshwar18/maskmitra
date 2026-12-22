"""Swaps private data for labels, and labels back for the real values."""

import re

from app.core.safe_log import log_error
from app.detection.base import Match
from app.detection.detect import detect
from app.detection.typed_label import LABEL
from app.masking.vault import Vault

# Secrets are never stored, so nothing can bring them back.
REMOVED_TYPES = {"API_KEY", "PASSWORD"}

# Characters nobody can see. Copied text often has them, and one inside a number hides the number
# from the detectors. The last two (\u200c, \u200d) shape Hindi words and emojis, so they are only
# removed next to plain English letters, digits and signs.
INVISIBLE = re.compile(
    "[\0\u00ad\u180e\u200b\u200e\u200f\u202a-\u202e\u2060-\u206f\ufeff]"
    "|(?<=[ -~])[\u200c\u200d]+|[\u200c\u200d]+(?=[ -~])"
)


class MaskingError(Exception):
    """The message could not be checked, so it must not be sent anywhere."""


def mask(text: str, vault: Vault) -> tuple[str, list[Match]]:
    """Return the text with labels in place of private data, and what was found."""
    try:
        text = INVISIBLE.sub("", text)  # first, so that no detector can be fooled
        matches = detect(text, vault.find_known_names(text))
        # Labels are given from first to last, so the first phone number is [PHONE_1].
        labels = [_label(match, text, vault) for match in matches]
        # Swapping goes from last to first, so the earlier positions stay correct.
        for match, label in reversed(list(zip(matches, labels))):
            text = text[: match.start] + label + text[match.end :]
        return vault.hide_known(text), matches
    except Exception as error:
        log_error(error)
        # "from None" drops the original error, whose text could contain the message.
        raise MaskingError(
            "Message blocked: it could not be checked for private data, so it was not sent."
        ) from None


def private_types(matches: list[Match]) -> list[str]:
    """The types that were found, each one once. TEXT is a label the user typed, not private."""
    return sorted({match.data_type for match in matches} - {"TEXT"})


def restore(text: str, vault: Vault) -> str:
    """Put the real values back. A label this conversation never made is left as it is."""
    return LABEL.sub(lambda found: vault.value_for(found[0]) or found[0], text)


def _label(match: Match, text: str, vault: Vault) -> str:
    if match.data_type in REMOVED_TYPES:
        return f"[REMOVED_{match.data_type}]"
    return vault.label_for(match.data_type, text[match.start : match.end])
