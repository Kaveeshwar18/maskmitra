"""Remembers which label stands for which real value."""

import re

from app.detection import names
from app.detection.base import SEPARATORS, Match


def clean(data_type: str, value: str) -> str:
    """Turn different ways of writing one value into the same text, so they share a label."""
    if data_type in ("EMAIL", "UPI", "TEXT"):
        return value.lower()  # dots and dashes matter here: a.b@example.com is not ab@example.com
    if data_type in ("NAME", "ADDRESS"):
        return " ".join(re.findall(r"\w+", value.lower()))  # keeps letters of every script
    cleaned = re.sub(r"[^a-z0-9]", "", value.lower())
    return cleaned[-10:] if data_type == "PHONE" else cleaned  # drops +91 or 0


class Vault:
    """The labels and values of one conversation. Make a new Vault for each conversation.

    Not a dataclass on purpose: printing a dataclass shows its contents, which would put
    private values into logs.
    """

    def __init__(self) -> None:
        self._labels: dict[tuple[str, str], str] = {}  # (type, cleaned value) -> label
        self._values: dict[str, str] = {}  # label -> value as first typed
        self.new: list[tuple[str, str, str]] = []  # label, type and value, still to be saved

    def add(self, label: str, data_type: str, value: str) -> None:
        self._labels[(data_type, clean(data_type, value))] = label
        self._values[label] = value

    def label_for(self, data_type: str, value: str) -> str:
        """Return the value's label, making a new one the first time it is seen."""
        key = (data_type, clean(data_type, value))
        if key not in self._labels:
            number = sum(known_type == data_type for known_type, _ in self._labels) + 1
            label = f"[{data_type}_{number}]"
            self.add(label, data_type, value)
            self.new.append((label, data_type, value))
        return self._labels[key]

    def value_for(self, label: str) -> str | None:
        return self._values.get(label)

    def find_known_names(self, text: str) -> list[Match]:
        """Find names and addresses from earlier in the chat, because the model can miss some.

        Example: it knows "Priya Sharma", and later only spots half of "PRIYA sharma".
        """
        return [
            Match(data_type, *found.span(), 1.0, names.KNOWN)
            for data_type, cleaned in self._labels
            if data_type in ("NAME", "ADDRESS")
            for found in _whole_word(cleaned).finditer(text)
        ]

    def hide_known(self, masked_text: str) -> str:
        """Last check: hide any value from this conversation that is still visible.

        Example: a mistyped Aadhaar number, repeated later without the word "Aadhaar".
        """
        for (data_type, cleaned), label in self._labels.items():
            if data_type != "TEXT":  # a typed "[PAN_1]" looks the same as our real label
                masked_text = _whole_word(cleaned).sub(label, masked_text)
        return masked_text


def _whole_word(cleaned: str) -> re.Pattern[str]:
    """Match a cleaned value in any style, but not inside a longer word."""
    value = SEPARATORS.join(re.escape(character) for character in cleaned)
    # The _ protects labels: somebody called Pan must not change [PAN_1].
    return re.compile(rf"(?<![A-Za-z0-9_]){value}(?![A-Za-z0-9_])", re.IGNORECASE)
