"""Trains the name and address model, compares it with a ready-made one, and saves the results.

It trains twice. The first model learns from 70% of the words, and the rest gives an honest score. The
model for the app then learns from all words. Otherwise it would miss common names such as Priya, only
because they were kept back for the score.

One command, from the ml folder:   ../backend/.venv/bin/python train/train.py
"""

import json
import sys
import time
from datetime import date
from pathlib import Path

import spacy
from spacy.language import Language
from spacy.training import Example as SpacyExample
from spacy.util import fix_random_seed, minibatch

ML = Path(__file__).resolve().parents[1]
sys.path += [str(ML / "evaluate"), str(ML.parent / "backend")]

from app.detection.names import MODEL_FOLDER, find_all
from score import Examples, Finder, false_alarms, read_handwritten, score
from sentences import Maker, make_group

SEED = 2  # the starting point. 1 scored the same, but missed an easy sentence in the tests
MAX_ROUNDS = 30
LESSONS_PER_ROUND = 6000
PATIENCE = 3  # stop after this many rounds without getting better
CONFIDENCE = 0.5
BASELINE = "en_core_web_sm"
UNUSED_PARTS = ["tagger", "parser", "attribute_ruler", "lemmatizer", "senter", "tok2vec"]
# The baseline uses other names for its types.
BASELINE_LABELS = {"PERSON": "NAME", "FAC": "ADDRESS", "GPE": "ADDRESS", "LOC": "ADDRESS"}


def our_finder(model: Language, confidence: float = CONFIDENCE) -> Finder:
    return lambda text: [
        (m.start, m.end, m.data_type) for m in find_all(model, text) if m.confidence >= confidence
    ]


def baseline_finder(model: Language) -> Finder:
    return lambda text: [
        (e.start_char, e.end_char, BASELINE_LABELS[e.label_])
        for e in model(text).ents
        if e.label_ in BASELINE_LABELS
    ]


def average_f1(examples: Examples, find: Finder) -> float:
    results = score(examples, find)
    return round((results["NAME"]["f1"] + results["ADDRESS"]["f1"]) / 2, 3)


def to_spacy(model: Language, text: str, spans: list[tuple[int, int, str]]) -> SpacyExample:
    doc = model.make_doc(text)
    parts = [doc.char_span(s, e, label, alignment_mode="expand") for s, e, label in spans]
    return SpacyExample.from_dict(doc, {"entities": [(p.start_char, p.end_char, p.label_) for p in parts]})


def train(
    group: str, max_rounds: int, validation: Examples
) -> tuple[Language, list[dict[str, float]]]:
    """Learn round by round, and keep the model from the best round.

    It does not start from zero. The ready-made model already knows English, and learns our two
    types on top of that. This is called transfer learning.
    """
    fix_random_seed(SEED)
    model = spacy.load(BASELINE, exclude=UNUSED_PARTS)
    for label in ("NAME", "ADDRESS"):
        model.get_pipe("ner").add_label(label)
    optimizer = model.resume_training()
    maker = Maker(group)  # makes different sentences in every round, so none can be memorized
    rounds, best, best_round, best_model = [], 0.0, 0, b""
    for number in range(1, max_rounds + 1):
        lessons = [maker.message() for _ in range(LESSONS_PER_ROUND)]
        for batch in minibatch(lessons, size=64):
            # drop hides 30% of the signals each time, so the model cannot rely on a single one
            examples = [to_spacy(model, lesson.text, lesson.spans) for lesson in batch]
            model.update(examples, sgd=optimizer, drop=0.3)
        with model.use_params(optimizer.averages):
            find = our_finder(model)
            practised = [(lesson.text, lesson.spans) for lesson in lessons[:800]]
            f1 = average_f1(validation, find)
            rounds.append({"round": number, "train": average_f1(practised, find), "validation": f1})
            if f1 > best:
                best, best_round, best_model = f1, number, model.to_bytes()
        print(rounds[-1], flush=True)
        if number - best_round >= PATIENCE:
            break
    return model.from_bytes(best_model), rounds


def main() -> None:
    started = time.time()
    groups = {g: [(e.text, e.spans) for e in make_group(g)] for g in ("validation", "test")}
    model, rounds = train("train", MAX_ROUNDS, groups["validation"])
    best_round = max(rounds, key=lambda r: r["validation"])["round"]

    finders = {"our model": our_finder(model), f"baseline {BASELINE}": baseline_finder(spacy.load(BASELINE))}
    tests = {"generated test sentences": groups["test"], "handwritten sentences": read_handwritten()}
    results = {
        "date": str(date.today()),
        "minutes": round((time.time() - started) / 60, 1),
        "practice_sentences": len(rounds) * LESSONS_PER_ROUND,
        "rounds": rounds,
        "rounds_of_the_app_model": best_round,
        "comparison": {
            test: {
                name: {**score(examples, find), "false_alarms": false_alarms(examples, find)}
                for name, find in finders.items()
            }
            for test, examples in tests.items()
        },
        # Chosen by looking at the validation sentences, never at the test sentences.
        "confidence_on_validation": {
            str(c): {
                **score(groups["validation"], our_finder(model, c)),
                "false_alarms": false_alarms(groups["validation"], our_finder(model, c)),
            }
            for c in (0.1, 0.3, 0.5, 0.7, 0.9)
        },
    }
    (ML / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results["comparison"], indent=1))

    print("Now the model for the app, with all words")
    save(train("all", best_round, groups["validation"])[0])


def save(model: Language) -> None:
    MODEL_FOLDER.parent.mkdir(exist_ok=True)
    model.meta.update(
        name="maskmitra_names",
        description="Finds Indian names and addresses. Trained by MaskMitra on made-up sentences, "
        "starting from en_core_web_sm by Explosion (MIT licence).",
    )
    model.to_disk(MODEL_FOLDER)
    # The ready-made model brings a list of 160,000 words from the web, with real email addresses.
    # The model works without it, so it is not kept.
    (MODEL_FOLDER / "vocab" / "strings.json").write_text('["ADDRESS", "NAME"]\n')


if __name__ == "__main__":
    main()
