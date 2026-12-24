"""Reads and writes the messages of the second exam. RULES.md explains the marks."""

import json
import re
import sys
from pathlib import Path

ML = Path(__file__).resolve().parents[1]
sys.path.append(str(ML / "train"))

import words

FILE = ML / "data" / "exam_2.jsonl"  # the first exam, test_messages.jsonl, is only for practice now

PRIVATE = (
    "AADHAAR", "PAN", "PHONE", "EMAIL", "UPI", "IFSC", "API_KEY", "PASSWORD", "NAME", "ADDRESS",
)  # fmt: skip
NEUTRAL = ("PLACE", "OTHER")
MARK = re.compile(rf"\[({'|'.join(PRIVATE + NEUTRAL)}) ([^\]]+)\]")

Span = tuple[int, int, str]  # start, end, type


def load() -> list[dict]:
    return [json.loads(line) for line in FILE.read_text().splitlines()]


def save(messages: list[dict]) -> None:
    lines = [json.dumps(message, ensure_ascii=False) + "\n" for message in messages]
    FILE.write_text("".join(lines))


def read_marks(marked: str) -> tuple[str, list[Span]]:
    """Turn "call [PHONE 98765 43210]" into the plain text and the positions of the private parts."""
    marked = marked.replace("~~", "")  # it cuts fake API keys in two, so secret scanners stay calm
    text, spans, position = "", [], 0
    for mark in MARK.finditer(marked):
        text += marked[position : mark.start()]
        spans.append((len(text), len(text) + len(mark[2]), mark[1]))
        text += mark[2]
        position = mark.end()
    return text + marked[position:], spans


def problems(marked: str) -> list[str]:
    """What is wrong with a message: an unknown mark, or a sentence that the training already used."""
    found = [f"unknown mark {mark}" for mark in re.findall(r"\[[A-Z_]+ [^\]]*\]?", MARK.sub("", marked))]
    return found + [f"this is a training sentence: {p}" for p in reused_patterns(marked)]


def reused_patterns(marked: str) -> list[str]:
    """Training sentences whose fixed words all appear, around the same kind of private item."""
    names = {"NAME": " name ", "ADDRESS": " address "}
    plain = MARK.sub(lambda mark: names.get(mark[1], f" {mark[2]} "), marked)
    plain = " ".join(re.findall(r"\w+", plain.lower()))
    return [pattern for pattern, regex in _PATTERNS if regex.search(plain)]


def _pattern_regex(pattern: str) -> re.Pattern[str] | None:
    pattern = pattern.replace("{newline}", " ")
    if len(re.findall(r"\w+", re.sub(r"\{\w+\}", " ", pattern))) < 3:
        return None  # too short to be special, such as "Regards, {name}"
    parts = []
    for part in re.split(r"(\{\w+\})", pattern):
        if part in ("{name}", "{address}"):
            parts.append(part[1:-1])
        elif part.startswith("{"):
            parts.append(r"\w+(?: \w+){0,2}")
        else:
            parts += re.findall(r"\w+", part.lower())
    return re.compile(rf"\b{' '.join(parts)}\b")


_PATTERNS = [
    (pattern, regex)
    for pattern in (
        words.NAME_SENTENCES
        + words.ADDRESS_SENTENCES
        + words.BOTH_SENTENCES
        + words.PLAIN_SENTENCES
        + words.FIRST_EXAM
    )
    if (regex := _pattern_regex(pattern))
]
