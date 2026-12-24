"""Lets MaskMitra and Microsoft Presidio find private data in the same messages.

From the ml folder:   .venv/bin/python evaluate/compare.py

It prints the tables and saves everything in evaluation.json. RULES.md has the rules.
"""

import json
import logging
import re
import sys
import time
from collections.abc import Callable
from datetime import date

from measure import Result, false_alarms, leaks, ordinary_text_hidden, score_type
from measure import visible_share, wrong_finds
from messages import ML, PRIVATE, Span, load, read_marks, words

sys.path.append(str(ML.parent / "backend"))

Finder = Callable[[str], list[Span]]

# Presidio's names for the types that we have too.
SAME_AS = {
    "PERSON": "NAME",
    "LOCATION": "ADDRESS",
    "PHONE_NUMBER": "PHONE",
    "EMAIL_ADDRESS": "EMAIL",
    "IN_PAN": "PAN",
    "IN_AADHAAR": "AADHAAR",
}
SHARED_TYPES = tuple(SAME_AS.values())
ROUNDS = 3  # for the speed


def maskmitra() -> Finder:
    from app.masking.mask import mask
    from app.masking.vault import Vault, _whole_word

    def find(text: str) -> list[Span]:
        vault = Vault()
        _, matches = mask(text, vault)
        spans = [(m.start, m.end, m.data_type) for m in matches]
        # The app's last step also hides a value where it stands a second time (Vault.hide_known).
        for data_type, cleaned in vault._labels:
            for again in _whole_word(cleaned).finditer(text):
                if not any(start < again.end() and again.start() < end for start, end, _ in spans):
                    spans.append((*again.span(), data_type))
        return spans

    return find


def presidio(indian_rules: bool) -> Finder:
    import presidio_analyzer.predefined_recognizers as recognizers
    from presidio_analyzer import AnalyzerEngine

    engine = AnalyzerEngine()
    if indian_rules:
        for name in dir(recognizers):
            if name.startswith("In") and name.endswith("Recognizer"):
                engine.registry.add_recognizer(getattr(recognizers, name)())

    def find(text: str) -> list[Span]:
        return [
            (found.start, found.end, SAME_AS.get(found.entity_type, found.entity_type))
            for found in engine.analyze(text=text, language="en")
        ]

    return find


def run(find: Finder, messages: list[tuple[str, list[Span]]]) -> tuple[list[Result], float]:
    """Return what was found in every message, and the average time for one message in ms."""
    for text, _ in messages[:20]:
        find(text)  # warm-up
    started = time.perf_counter()
    for _ in range(ROUNDS):
        results = [Result(text, answers, find(text)) for text, answers in messages]
    return results, (time.perf_counter() - started) * 1000 / (ROUNDS * len(messages))


def names_by_training(results: list[Result]) -> dict[str, dict[str, float | int]]:
    """How many names were hidden, split by how many of their words the training had."""
    known = {name.lower() for name in words.FIRST_NAMES + words.LAST_NAMES}
    groups: dict[str, list[Result]] = {"every word": [], "some words": [], "no word": []}
    for result in results:
        for item in result.answers:
            if item[2] == "NAME":
                parts = set(re.findall(r"\w+", result.text[item[0] : item[1]].lower()))
                group = "every word" if parts <= known else "some words" if parts & known else "no word"
                groups[group].append(Result(result.text, [item], result.found))
    scores = {group: score_type(items, "NAME") for group, items in groups.items()}
    return {group: {"names": s["items"], "recall": s["recall"]} for group, s in scores.items()}


def list_mistakes(messages: list[dict], results: list[Result]) -> dict[str, list[dict]]:
    """Every leak and every wrong detection, to read and to learn from."""
    leaked, wrong = [], []
    for message, result in zip(messages, results):
        for item in result.private():
            if share := visible_share(result, item):
                start, end, kind = item
                hidden = {i for s, e, _ in result.found for i in range(s, e)}
                visible = "".join(result.text[i] if i not in hidden else "·" for i in range(start, end))
                if kind == "API_KEY":
                    visible = visible[:8] + "..."  # so that secret scanners raise no alarm
                leaked.append(
                    {"id": message["id"], "type": kind, "visible": visible, "share": round(share, 2)}
                )
        for start, end, kind in wrong_finds(result):
            wrong.append({"id": message["id"], "taken_for": kind, "text": result.text[start:end]})
    order = {kind: number for number, kind in enumerate(SEVERITY)}
    leaked.sort(key=lambda leak: (order[leak["type"]], -leak["share"], leak["id"]))
    return {"leaks": leaked, "wrong_detections": wrong}


SEVERITY = (
    "PASSWORD", "API_KEY", "AADHAAR", "PAN", "UPI", "IFSC", "PHONE", "EMAIL", "ADDRESS", "NAME",
)  # fmt: skip


def rounded(value: object) -> object:
    if isinstance(value, float):
        return round(value, 3)
    if isinstance(value, dict):
        return {key: rounded(part) for key, part in value.items()}
    if isinstance(value, list):
        return [rounded(part) for part in value]
    return value


def main() -> None:
    logging.disable(logging.WARNING)  # Presidio reports every type that it leaves out
    raw = load()
    messages = [read_marks(message["message"]) for message in raw]
    report = {
        "date": str(date.today()),
        "messages": len(raw),
        "confirmed_by_a_person": sum(message["checked"] for message in raw),
        "corrected_by_a_person": sum(message.get("changed", False) for message in raw),
        "systems": {},
    }
    systems = {
        "MaskMitra": maskmitra,
        "Presidio, default": lambda: presidio(indian_rules=False),
        "Presidio, Indian rules on": lambda: presidio(indian_rules=True),
    }
    for name, start in systems.items():
        results, speed = run(start(), messages)
        report["systems"][name] = {
            "types": {kind: score_type(results, kind) for kind in PRIVATE},
            "leaks": leaks(results),
            # Added after the first run, because it is fair to Presidio: only the types it knows.
            "leaks_in_types_that_both_know": leaks(results, SHARED_TYPES),
            "leaks_by_kind_of_message": {
                group: leaks([r for r, m in zip(results, raw) if group in (m["language"], m["style"])])
                for group in ("english", "hinglish", "normal", "misspelled", "odd spacing")
            },
            "names_by_training": names_by_training(results),
            "false_alarms": false_alarms(results),
            "ordinary_text_hidden": ordinary_text_hidden(results),
            "milliseconds_per_message": speed,
        }
        if name == "MaskMitra":
            mistakes = list_mistakes(raw, results)
    report["mistakes_of_maskmitra"] = mistakes
    (ML / "evaluation.json").write_text(json.dumps(rounded(report), indent=1, ensure_ascii=False) + "\n")
    print_tables(report)


def print_tables(report: dict) -> None:
    systems = report["systems"]
    print(f"{report['messages']} messages, {report['confirmed_by_a_person']} confirmed by a person\n")
    print("| Type | Items | " + " | ".join(f"{name}: P / R / F1" for name in systems) + " |")
    print("|---|---|" + "---|" * len(systems))
    for kind in PRIVATE:
        cells = []
        for system in systems.values():
            score = system["types"][kind]
            numbers = f"{score['precision']:.2f} / {score['recall']:.2f} / {score['f1']:.2f}"
            cells.append(numbers if score["finds"] else "none found")
        print(f"| {kind} | {score['items']} | " + " | ".join(cells) + " |")
    print("\n| | " + " | ".join(systems) + " |\n|---|" + "---|" * len(systems))
    rows = {
        "Messages with a leak": lambda s: f"{s['leaks']['share']:.0%} "
        f"({s['leaks']['share_is_between'][0]:.0%} to {s['leaks']['share_is_between'][1]:.0%})",
        "The same, only types that both know": lambda s: f"{s['leaks_in_types_that_both_know']['share']:.0%}",
        "With a completely visible item": lambda s: f"{s['leaks']['completely_visible_share']:.0%}",
        "Wrong detections": lambda s: s["false_alarms"]["wrong_detections"],
        "Harmless messages with one": lambda s: f"{s['false_alarms']['share']:.0%}",
        "Ordinary text hidden": lambda s: f"{s['ordinary_text_hidden']:.1%}",
        "Time per message": lambda s: f"{s['milliseconds_per_message']:.1f} ms",
    }
    for group in ("every word", "some words", "no word"):
        rows[f"Names of which the training had {group}"] = lambda s, group=group: (
            f"{s['names_by_training'][group]['recall']:.0%} of {s['names_by_training'][group]['names']}"
        )
    for name, value in rows.items():
        print(f"| {name} | " + " | ".join(str(value(system)) for system in systems.values()) + " |")


if __name__ == "__main__":
    main()
