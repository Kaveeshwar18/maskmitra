"""Counts how well a system did. RULES.md explains the rules in words."""

import random
from collections.abc import Iterable
from dataclasses import dataclass

from messages import PRIVATE, Span


@dataclass(frozen=True)
class Result:
    """One message with the right answers, and what a system found in it."""

    text: str
    answers: list[Span]
    found: list[Span]

    def letters(self, spans: Iterable[Span]) -> set[int]:
        """The positions of the letters and digits inside the spans."""
        return {i for start, end, _ in spans for i in range(start, end) if self.text[i].isalnum()}

    def private(self) -> list[Span]:
        return [answer for answer in self.answers if answer[2] in PRIVATE]

    def neutral(self, kind: str) -> set[int]:
        """What is neither right nor wrong for a find of this type."""
        ignored = ("OTHER", "PLACE") if kind == "ADDRESS" else ("OTHER",)
        return self.letters(answer for answer in self.answers if answer[2] in ignored)


def merge(spans: Iterable[Span]) -> list[Span]:
    """Join overlapping finds of the same type, so that they count once."""
    merged: list[Span] = []
    for start, end, kind in sorted(spans, key=lambda span: (span[2], span[0])):
        if merged and merged[-1][2] == kind and start < merged[-1][1]:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]), kind)
        else:
            merged.append((start, end, kind))
    return merged


def score_type(results: list[Result], kind: str) -> dict[str, float | int]:
    recalls, precisions = [], []
    for result in results:
        finds = merge(span for span in result.found if span[2] == kind)
        items = [answer for answer in result.answers if answer[2] == kind]
        hidden, private = result.letters(finds), result.letters(items)
        for item in items:
            own = result.letters([item])
            recalls.append(len(own & hidden) / len(own))
        for find in finds:
            if own := result.letters([find]) - result.neutral(kind):
                precisions.append(len(own & private) / len(own))
    recall, precision = _average(recalls), _average(precisions)
    return {
        "items": len(recalls),
        "finds": len(precisions),
        "precision": precision,
        "recall": recall,
        "f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0,
    }


def visible_share(result: Result, item: Span) -> float:
    """How much of a private item stays visible, whatever it was taken for."""
    own = result.letters([item])
    return len(own - result.letters(result.found)) / len(own)


def leaks(
    results: list[Result], types: tuple[str, ...] = PRIVATE
) -> dict[str, float | int | list[float]]:
    """Count the messages in which something private stays visible, partly or completely."""
    shares = [
        [visible_share(result, item) for item in items]
        for result in results
        if (items := [item for item in result.private() if item[2] in types])
    ]
    partly = [max(items) > 0 for items in shares]
    completely = [max(items) == 1 for items in shares]
    return {
        "messages_with_private_data": len(shares),
        "messages_with_a_leak": sum(partly),
        "share": _average(partly),
        "share_is_between": _spread(partly),
        "messages_with_a_completely_visible_item": sum(completely),
        "completely_visible_share": _average(completely),
    }


def wrong_finds(result: Result) -> list[Span]:
    """Finds of our ten types that touch nothing private."""
    private = result.letters(result.private())
    wrong = []
    for find in merge(span for span in result.found if span[2] in PRIVATE):
        own = result.letters([find]) - result.neutral(find[2])
        if own and not own & private:
            wrong.append(find)
    return wrong


def false_alarms(results: list[Result]) -> dict[str, float | int]:
    without = [result for result in results if not result.private()]
    # A message with a bank account number is not a fair example of "nothing private in it".
    without = [r for r in without if all(kind == "PLACE" for _, _, kind in r.answers)]
    hit = [bool(wrong_finds(result)) for result in without]
    return {
        "wrong_detections": sum(len(wrong_finds(result)) for result in results),
        "messages_without_private_data": len(without),
        "of_these_with_a_wrong_detection": sum(hit),
        "share": _average(hit),
    }


def ordinary_text_hidden(results: list[Result]) -> float:
    ordinary = hidden = 0
    for result in results:
        rest = result.letters([(0, len(result.text), "")]) - result.letters(result.answers)
        ordinary += len(rest)
        hidden += len(rest & result.letters(result.found))
    return hidden / ordinary


def _average(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _spread(values: list[bool]) -> list[float]:
    """Where the share would lie in 95 of 100 other samples of this size (a bootstrap interval).

    It draws the same number of messages again and again, with repetition, and looks how much the
    share jumps around. That shows how much of a difference could be luck.
    """
    rng = random.Random(1)
    shares = sorted(_average(rng.choices(values, k=len(values))) for _ in range(2000))
    return [shares[50], shares[1949]]
