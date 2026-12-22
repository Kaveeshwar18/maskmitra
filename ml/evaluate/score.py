"""Compares found names and addresses with the right answers."""

import re
from collections.abc import Callable
from pathlib import Path

HANDWRITTEN = Path(__file__).parents[1] / "data" / "handwritten.txt"

Span = tuple[int, int, str]
Finder = Callable[[str], list[Span]]
Examples = list[tuple[str, list[Span]]]


def read_handwritten() -> Examples:
    examples = []
    for line in HANDWRITTEN.read_text().splitlines():
        if line and not line.startswith("#"):
            text, spans = "", []
            for part in re.split(r"(\[(?:NAME|ADDRESS) [^\]]+\])", line):
                if private := re.fullmatch(r"\[(NAME|ADDRESS) ([^\]]+)\]", part):
                    spans.append((len(text), len(text) + len(private[2]), private[1]))
                    part = private[2]
                text += part
            examples.append((text, spans))
    return examples


def words_inside(text: str, spans: list[Span], label: str) -> set[int]:
    """The start of every word that lies in a span with this label."""
    inside = {i for start, end, kind in spans if kind == label for i in range(start, end)}
    return {word.start() for word in re.finditer(r"\w+", text) if word.start() in inside}


def score(examples: Examples, find: Finder) -> dict[str, dict[str, float]]:
    """Count word by word, so finding half of an address counts as half.

    precision  how much of what was hidden is really private
    recall     how much of what is private was hidden
    f1         both in one number, and low if either one is low
    exact      share of the names or addresses found with exactly the right start and end
    """
    results = {}
    for label in ("NAME", "ADDRESS"):
        right = hidden = private = exact = total = 0
        for text, answers in examples:
            found = find(text)
            hidden_words = words_inside(text, found, label)
            private_words = words_inside(text, answers, label)
            right += len(hidden_words & private_words)
            hidden += len(hidden_words)
            private += len(private_words)
            exact += len({s for s in answers if s[2] == label} & set(found))
            total += sum(s[2] == label for s in answers)
        precision, recall = right / max(hidden, 1), right / max(private, 1)
        results[label] = {
            "precision": round(precision, 3),
            "recall": round(recall, 3),
            "f1": round(2 * precision * recall / max(precision + recall, 1e-9), 3),
            "exact": round(exact / max(total, 1), 3),
        }
    return results


def false_alarms(examples: Examples, find: Finder) -> float:
    """The share of messages without private data in which something was hidden anyway."""
    plain = [text for text, answers in examples if not answers]
    return round(sum(bool(find(text)) for text in plain) / max(len(plain), 1), 3)
