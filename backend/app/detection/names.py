"""Finds names and addresses with our own trained model. ml/ has the training.

A name has no fixed shape, so no rule can find it. The model learned from example sentences to
look at the word and at the words around it.
"""

import os
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

import spacy
from spacy.language import Language

from app.detection.base import Match

MODEL_FOLDER = Path(__file__).resolve().parents[2] / "models" / "names"
DETECTOR = "name_model"
KNOWN = "known_name"  # a name from earlier in the chat, see Vault.find_known_names

# All messages wait in line for this one thread. Every thread that runs the model keeps some memory
# afterwards, and 40 of them crashed a server with 512 MB.
_model_thread = ThreadPoolExecutor(max_workers=1)


@lru_cache  # loading takes a moment, so it happens once
def load_model() -> Language:
    return spacy.load(MODEL_FOLDER)


def minimum_confidence() -> float:
    """NAME_CONFIDENCE in .env. Lower hides more, also by mistake. Higher misses more."""
    value = float(os.environ.get("NAME_CONFIDENCE") or 0.5)
    if not 0 < value <= 1:
        raise ValueError("NAME_CONFIDENCE in .env must be above 0 and at most 1.")
    return value


def find(text: str) -> list[Match]:
    lowest = minimum_confidence()
    matches = _model_thread.submit(find_all, load_model(), text).result()
    return [match for match in matches if match.confidence >= lowest]


def find_all(model: Language, text: str) -> list[Match]:
    """Return everything the model considers, with its confidence, also the unlikely parts.

    The model keeps the 8 best ways to read the text. If a name is in ways that together have 90%
    of the points, its confidence is 0.9.
    """
    words = model.make_doc(text)
    if not words:
        return []
    ner = model.get_pipe("ner")
    beam = ner.beam_parse([words], beam_width=8, beam_density=0.0001)[0]
    points: dict[tuple[int, int, str], float] = {}
    for share, found in ner.moves.get_beam_parses(beam):
        for first, end, label in found:
            points[(first, end, label)] = points.get((first, end, label), 0.0) + share
    matches = []
    for (first, end, label), confidence in points.items():
        # Signs at the edges, as in "Pune,", are not part of the name.
        inside = [word for word in words[first:end] if any(c.isalnum() for c in word.text)]
        # More and Will are names, but "more" and "will" in small letters are nearly always not.
        if not all(word.is_stop and word.is_lower for word in inside):
            start, stop = inside[0].idx, inside[-1].idx + len(inside[-1])
            matches.append(Match(label, start, stop, min(confidence, 1.0), DETECTOR))
    return matches
