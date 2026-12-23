"""Do the AI's answers stay useful after masking? You are the judge.

From the ml folder, first ask the real AI, then score its answers:

    ../backend/.venv/bin/python evaluate/answers.py ask
    ../backend/.venv/bin/python evaluate/answers.py score

For every question in data/questions.txt, the AI answers twice: once it gets the masked question, as
in the app, and once the question as it was typed. That is only allowed here because all questions
are made up. You see both answers in random order and do not know which is which.
"""

import json
import os
import random
import sys
import time
from collections.abc import Callable

from messages import ML

sys.path.append(str(ML.parent / "backend"))

from app.core.settings import load_env_file
from app.llm.base import LLM, LLMError
from app.llm.groq import GroqLLM
from app.masking.mask import mask, restore
from app.masking.vault import Vault

QUESTIONS = ML / "data" / "questions.txt"
ANSWERS = ML / "data" / "answers.json"
NEEDS_THE_VALUE = 5  # the last five questions, see questions.txt


def read_questions() -> list[str]:
    return [q for q in QUESTIONS.read_text().splitlines() if q and not q.startswith("#")]


def ask_twice(question: str, ai: LLM, pause: Callable[[float], None] = time.sleep) -> dict:
    vault = Vault()
    masked, _ = mask(question, vault)
    return {
        "question": question,
        "masked_question": masked,
        "answer_after_masking": restore(_ask(masked, ai, pause), vault),
        "answer_without_masking": _ask(question, ai, pause),
        "masked_one_is_first": random.random() < 0.5,
    }


def _ask(text: str, ai: LLM, pause: Callable[[float], None]) -> str:
    for _ in range(5):
        try:
            return ai.reply([{"role": "user", "content": text}])
        except LLMError as error:  # the free plan allows only a few questions per minute
            problem = error
            print("  ", error, "Trying again in 20 seconds.")
            pause(20)
    raise problem


def ask() -> None:
    load_env_file()
    key = os.environ.get("LLM_API_KEY")
    if not key:
        sys.exit("LLM_API_KEY in .env is empty. This test needs the real AI.")
    questions = read_questions()
    print(f"This sends {len(questions)} made-up questions to Groq, each one masked and unmasked.")
    if input("Go on? (y/n) ").strip().lower() != "y":
        sys.exit("Nothing was sent.")
    ai, answers = GroqLLM(key), []
    for number, question in enumerate(questions, 1):
        print(f"{number} of {len(questions)}")
        answers.append(ask_twice(question, ai))
        ANSWERS.write_text(json.dumps(answers, indent=1, ensure_ascii=False) + "\n")
    print("Done. Now score them:  ../backend/.venv/bin/python evaluate/answers.py score")


def score(answers: list[dict], ask_user: Callable[[str], str] = input) -> None:
    """Ask for 1 to 5 points for each answer that has none yet."""
    for number, item in enumerate(answers, 1):
        if "points_after_masking" in item:
            continue
        both = [("points_after_masking", item["answer_after_masking"])]
        both.append(("points_without_masking", item["answer_without_masking"]))
        if not item["masked_one_is_first"]:
            both.reverse()
        print(f"\n\033[1mQuestion {number} of {len(answers)}\033[0m\n{item['question']}")
        for name, (_, answer) in zip("AB", both):
            print(f"\n\033[1mAnswer {name}\033[0m\n{answer}")
        print("\n1 = useless, 3 = usable with changes, 5 = exactly what I wanted")
        points = {}
        for name, (field, _) in zip("AB", both):
            while (given := ask_user(f"Points for answer {name} (1 to 5): ").strip()) not in list("12345"):
                print("Please type a number from 1 to 5.")
            points[field] = int(given)
        item.update(points)
        ANSWERS.write_text(json.dumps(answers, indent=1, ensure_ascii=False) + "\n")


def summary(answers: list[dict]) -> str:
    lines = []
    groups = {
        "Private part is a detail": answers[:-NEEDS_THE_VALUE],
        "Answer needs the private part": answers[-NEEDS_THE_VALUE:],
        "All": answers,
    }
    for name, items in groups.items():
        after = [item["points_after_masking"] for item in items]
        without = [item["points_without_masking"] for item in items]
        as_good = sum(a >= w for a, w in zip(after, without))
        lines.append(
            f"| {name} | {len(items)} | {sum(after) / len(items):.1f} "
            f"| {sum(without) / len(items):.1f} | {as_good} |"
        )
    header = "| Questions | Number | Masked | Not masked | Masked was as good or better |"
    return "\n".join([header, "|---|---|---|---|---|", *lines])


def main() -> None:
    if sys.argv[1:] == ["ask"]:
        ask()
    elif sys.argv[1:] == ["score"]:
        if not ANSWERS.exists():
            sys.exit("There are no answers yet. Run it with the word ask first.")
        answers = json.loads(ANSWERS.read_text())
        try:
            score(answers)
        except (EOFError, KeyboardInterrupt):
            sys.exit("\nStopped. Your points so far are saved.")
        print("\n" + summary(answers))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
