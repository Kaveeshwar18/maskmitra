"""Builds practice sentences from words.py, in three groups that share nothing.

train       the model learns from these
validation  checked after every round, to know when to stop
test        used once at the end, for the score

The words and the sentence patterns are divided before any sentence is made. If a test name had
also been in the training sentences, the model could simply remember it, and the score would look
better than it is. That mistake is called data leakage.

A fourth group, "all", has everything. Only the model for the app learns from it, after the score.
"""

import random
import re
from dataclasses import dataclass

import words

GROUPS = ("train", "validation", "test")
TEST_SIZE = 800
ADDRESS_PARTS = ("AREAS", "STREETS", "BUILDINGS", "LANDMARKS", "VILLAGES", "CITIES")

Span = tuple[int, int, str]  # start, end, NAME or ADDRESS


@dataclass(frozen=True)
class Example:
    text: str
    spans: list[Span]


def divide(items: list[str], group: str) -> list[str]:
    """Return one group's share: 70% for train and 15% for each of the others. "all" gets everything."""
    items = sorted(set(items))
    if group == "all":
        return items
    random.Random(7).shuffle(items)  # a fixed number, so the division is always the same
    first, second = int(len(items) * 0.7), int(len(items) * 0.85)
    return {"train": items[:first], "validation": items[first:second], "test": items[second:]}[group]


class Maker:
    """Makes the sentences of one group, from that group's share of the words."""

    def __init__(self, group: str) -> None:
        self.rng = random.Random(f"maskmitra {group}")
        self.first = divide(words.FIRST_NAMES, group)
        self.last = divide([n for n in words.LAST_NAMES if n not in words.FIRST_NAMES], group)
        self.places = {
            kind: [place.replace("_", " ") for place in divide(getattr(words, kind), group)]
            for kind in ADDRESS_PARTS
        }
        self.ordinary = [divide(words.ENGLISH_WORDS, group), divide(words.HINDI_WORDS, group)]
        self.things = [t.replace("_", " ") for t in divide(words.OTHER_CAPITALS, group)]
        self.patterns = [
            (weight, divide(patterns, group))
            for weight, patterns in (
                (40, words.NAME_SENTENCES),
                (20, words.ADDRESS_SENTENCES),
                (10, words.BOTH_SENTENCES),
                (55, words.PLAIN_SENTENCES),
                (55, words.FIRST_EXAM),
            )
        ]

    def name(self) -> str:
        r = self.rng
        first, last = r.choice(self.first), r.choice(self.last)
        if r.random() < 0.40:
            first = self.invented_name() if r.random() < 0.5 else self.mixed_name(self.first)
        if r.random() < 0.25:
            last = self.mixed_name(self.last)
        if r.random() < 0.08:  # some people write a name in small letters or in capitals
            first, last = r.choice([(first.lower(), last.lower()), (first.upper(), last.upper())])
        style = r.random()
        if style < 0.35:
            return first
        if style < 0.45:
            return last  # as in "Dr Mehta" or "Mishra ji"
        if style < 0.85:
            return f"{first} {last}"
        if style < 0.90:
            return f"{first} {r.choice('ABDGHJKMNPRSTV')} {last}"
        if style < 0.95:
            return f"{r.choice('ABDGHJKMNPRSTV')}. {first}"
        return f"{first} {r.choice(self.first)} {last}"

    def invented_name(self) -> str:
        r = self.rng
        sounds = r.choices(words.SYLLABLES, k=r.choice([1, 2, 2]))
        return ("".join(sounds) + r.choice(words.ENDINGS)).capitalize()

    def mixed_name(self, names: list[str]) -> str:
        """The start of one name and the end of another, as in Priya + Suresh = Priesh."""
        start, end = self.rng.sample(names, 2)
        return start[: (len(start) + 1) // 2] + end[len(end) // 2 :].lower()

    def address(self) -> str:
        r = self.rng
        area, street, building, landmark, village, city = (
            r.choice(self.places[kind]) for kind in self.places
        )
        state = r.choice(words.STATES).replace("_", " ")
        number = r.choice([str(r.randint(1, 999)), f"{r.randint(1, 99)}/{r.randint(1, 40)}",
                           f"{r.choice('ABCD')}-{r.randint(1, 300)}", f"{r.randint(1, 20)}{r.choice('ABC')}"])
        door = r.choice(["H.No. {}", "House no {}", "Flat {}", "Flat no. {}", "{}", "Plot {}", "#{}",
                         "Door No {}", "makan no {}", "Shop {}"]).format(number)
        pin = f"{r.randint(1, 8)}{r.randint(10000, 99999)}"
        parts = r.choice([
            [door, building, area, city],
            [door, street, area, city],
            [door, street, city],
            [f"{door} {building}", street, area],
            [f"{number} {street}", city],
            [door, area],
            [door, f"near {landmark}", area, city],
            [f"village {village}", f"post {r.choice(self.places['VILLAGES'])}", f"dist {city}", state],
            [f"{r.randint(1, 9)}th floor", building, street, area, city],
            [building, area, city],
            [f"gali no {r.randint(1, 20)}", area, city],
            [f"ward no {r.randint(1, 40)}", village, f"jila {city}", state],
            [f"gram {village}", f"tehsil {r.choice(self.places['VILLAGES'])}", f"zila {city}"],
            [f"Block {r.choice('ABCDEFG')}", door, area, city],
            [door, f"{r.randint(1, 9)}{r.choice(['st', 'nd', 'rd', 'th'])} {r.choice(['Main', 'Cross', 'Block', 'Stage'])}", area, city],
            [f"{number} {area}", city],
            [f"{r.choice(['Quarter No', 'Survey No.', 'Khasra No', 'Row House', 'Villa', 'Bungalow'])} {number}", area, city],
            [f"{r.randint(1, 60)} {village}", city],
            [f"{r.choice(['Tower', 'Wing'])} {r.choice('ABCD1234')}", door, building, street, city],
        ])
        joint = r.choice([", ", ", ", ", ", " ", ","])
        end = r.choice(["", "", f" {pin}", f" - {pin}", f"-{pin}", f"{joint}{state} {pin}"])
        return joint.join(parts) + end

    def other(self, kind: str) -> str:
        r = self.rng
        digits = lambda count: "".join(r.choices("0123456789", k=count))
        letters = lambda count: "".join(r.choices("ABCDEFGHJKLMNPRSTUVWXYZ", k=count))
        word = lambda: r.choice(self.ordinary[0])
        return {
            "id": lambda: r.choice([digits(5), f"#{digits(6)}", f"{letters(2)}{digits(7)}", f"{digits(4)}-{digits(6)}", f"{letters(3)}-{digits(4)}", f"{digits(3)}-{digits(7)}-{digits(7)}", f"{letters(3)}_{digits(1)}"]),
            "date": lambda: r.choice(["{0}-{1}-{2}", "{0}/{1}/{2}", "{0}.{1}.{2}", "{2}-{1}-{0}"]).format(f"{r.randint(1, 28):02}", f"{r.randint(1, 12):02}", r.randint(2019, 2026)),
            "phone": lambda: r.choice(["", "", "+91 ", "+91-", "0"]) + r.choice("6789") + r.choice([digits(9), f"{digits(4)} {digits(5)}"]),
            "email": lambda: f"{r.choice([word(), r.choice(self.first).lower()])}{r.choice(['', '.', '_'])}{r.choice([word(), digits(2)])}@{r.choice(['example.com', 'mail.example', 'example.in'])}",
            "upi": lambda: f"{r.choice(self.first).lower()}{digits(2)}@{r.choice(['okaxis', 'ybl', 'paytm', 'oksbi'])}",
            "pan": lambda: letters(5) + digits(4) + letters(1),
            "aadhaar": lambda: f"{digits(4)}{r.choice([' ', '-', ''])}{digits(4)} {digits(4)}",
            "code": lambda: r.choice([word(), word().upper(), f"{word()}_{word()}", word() + word().capitalize(), f"${word()}"]),
            "ifsc": lambda: f"{letters(4)}0{digits(6)}",
            "word": lambda: self.any_word(),
            "thing": lambda: r.choice(self.things),
            "city": lambda: r.choice(self.places["CITIES"]),
            "state": lambda: r.choice(words.STATES).replace("_", " "),
            "amount": lambda: r.choice([str(r.randint(1, 99) * 500), f"{r.randint(1, 99)},{r.randint(100, 999)}"]),
            "number": lambda: str(r.randint(2, 12)),
            "time": lambda: r.choice([f"{r.randint(1, 12)} pm", f"{r.randint(1, 12)}:30", f"{r.randint(1, 12)} baje"]),
            "day": lambda: r.choice("Monday Tuesday Wednesday Friday Sunday somwar shukrawar kal".split()),
            "month": lambda: r.choice("January March April June August November December".split()),
            "relation": lambda: r.choice(words.RELATIONS),
            "rishta": lambda: r.choice(words.RISHTE).replace("_", " "),
            "newline": lambda: "\n",
        }[kind]()

    def sentence(self) -> Example:
        """Fill one pattern, and note where the private parts are."""
        weights = [weight for weight, _ in self.patterns]
        pattern = self.rng.choice(self.rng.choices([p for _, p in self.patterns], weights)[0])
        text, spans = "", []
        if self.rng.random() < 0.08:
            text = self.ordinary_words() + self.rng.choice([" ", ", ", ". "])
        for piece in re.split(r"(\{\w+\})", pattern):
            if piece in ("{name}", "{address}"):
                if piece == "{name}" and self.rng.random() < 0.12:
                    text += self.rng.choice(words.BEFORE_NAMES).replace("_", " ") + " "
                value = self.name() if piece == "{name}" else self.address()
                spans.append((len(text), len(text) + len(value), piece[1:-1].upper()))
                text += value
                if piece == "{name}" and self.rng.random() < 0.14:
                    text += " " + self.rng.choice(words.AFTER_NAMES).replace("_", " ")
            elif re.fullmatch(r"\{\w+\}", piece):
                text += self.other(piece[1:-1])
            else:
                text += self.misspell(self.swap_words(piece))
        if self.rng.random() < 0.12:
            text += self.rng.choice([" ", ", ", ". "]) + self.ordinary_words()
        return self.restyle(text, spans)

    def ordinary_words(self) -> str:
        """A few ordinary words, sometimes with capitals, because a capital does not mean a name."""
        r = self.rng
        few = r.choices(r.choice(self.ordinary), k=r.randint(1, 7))
        text = " ".join(few)
        return r.choice([text, text, text.capitalize(), text.title()])

    def any_word(self) -> str:
        """An everyday word in a place where a name could stand. It teaches what is not a name."""
        word = self.rng.choice(self.rng.choice(self.ordinary))
        return self.rng.choice([word, word, word.capitalize()])

    def swap_words(self, text: str) -> str:
        """Put other ordinary words into the pattern, so it cannot be learned by heart."""
        if self.rng.random() < 0.6:
            return text

        def swap(old: re.Match[str]) -> str:
            if self.rng.random() > 0.2:
                return old[0]
            new = self.rng.choice(self.rng.choice(self.ordinary))
            return new.capitalize() if old[0][0].isupper() else new

        return re.sub(r"\b[A-Za-z][a-z]{3,}\b", swap, text)

    def misspell(self, text: str) -> str:
        """Sometimes leave out or double a letter, as people do when typing fast, or most vowels."""
        if self.rng.random() < 0.06:
            return re.sub(r"(?<=[a-z])[aeiou](?=[a-z])", "", text)  # "mujhe nahi pata": "mjhe nhi pta"
        if len(text) > 8 and self.rng.random() < 0.15:
            spot = self.rng.randrange(1, len(text) - 1)
            if text[spot].isalpha():
                return text[:spot] + self.rng.choice(["", text[spot] * 2]) + text[spot + 1 :]
        return text

    def restyle(self, text: str, spans: list[Span]) -> Example:
        """Many people type everything in small letters, and some in capitals."""
        style = self.rng.random()
        if style < 0.35:
            text = text.lower()
        elif style < 0.40:
            text = text.upper()
        if self.rng.random() < 0.05:
            return self.widen(text, spans)
        return Example(text, spans)

    def widen(self, text: str, spans: list[Span]) -> Example:
        """Put several spaces between the words, as in copied text."""
        wide, places = "", [0]  # places: where every letter of the old text stands now
        for letter in text:
            wide += letter * self.rng.choice([1, 2, 3]) if letter == " " else letter
            places.append(len(wide))
        return Example(wide, [(places[start], places[end], label) for start, end, label in spans])

    def message(self) -> Example:
        """One to three sentences, because real messages say more than one thing."""
        text, spans = "", []
        if self.rng.random() < 0.06:
            return Example(self.ordinary_words(), [])
        for _ in range(self.rng.choices([1, 2, 3], [70, 20, 10])[0]):
            if text:
                text += self.rng.choice([" ", ". ", "\n", ", "])
            part = self.sentence()
            spans += [(start + len(text), end + len(text), label) for start, end, label in part.spans]
            text += part.text
        return Example(text, spans)


def make_group(group: str, size: int = TEST_SIZE) -> list[Example]:
    maker = Maker(group)
    return [maker.message() for _ in range(size)]


if __name__ == "__main__":
    for group in GROUPS:
        print(f"\n--- {group}")
        for example in make_group(group, 6):
            text = example.text
            for start, end, label in reversed(example.spans):
                text = f"{text[:start]}[{label} {text[start:end]}]{text[end:]}"
            print(text)
