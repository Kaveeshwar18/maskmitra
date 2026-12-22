"""Finds passwords by the words around them. They are removed for good and never stored.

The weaker the wording, the more the value itself must look like a password:

1. After a linking word, as in "password is rocky": anything except an ordinary word.
2. Right after the word, as in "password 123456": it has a digit, a symbol or quotes.
3. Before the word, as in "rocky is my password": only as a statement of its own.
4. Anywhere near the word: it looks like Rocky@123, rocky123 or xK9mP2vL.
"""

import re

from app.detection.base import Match, looks_random, word_is_nearby

# Also covers misspellings such as pasword and passward. "pass" alone is an everyday word,
# so it only counts right before : or =
WORD = r"""(?:pa+s+\s?w[oa]?r?d(?:['’]?s)?|(?<![a-z])(?:ps?wd|passcode|pass(?=\s*[:=])))["']?"""

QUOTED = r""""[^"\n]+"|'[^'\n]+'"""

# "for my laptop", "of the office wifi". It stops at "and" or a second "my", because in "forgot
# the password for gmail and my number is 98765 43210" the number is not the password.
PLACE = (
    r"\s+(?:(?:for|of|on|in|at)(?:\s+(?:my|mera|the))?|to\s+(?:my|the))"
    r"(?:\s+(?!(?:and|aur|my|mera)\b)[^\s,;:?!]+(?<!\.)){1,3}?"
)

# One or more linking words or signs. The * is for bold text such as **Password:** x
# An arrow needs a space before it, because web pages are full of <label for="password">Text
LINK = r"(?:\s*(?:\b(?:is|are|was|hai|h)\b|[:=*→]|-+>?(?=\s)|(?<=\s)>+))+"

# Rule 1: "password is x", "password (temporary): x", "password for my laptop is x"
# The (?=...) only peeks at the value, so in "password: password is x" both get checked.
AFTER_LINK = re.compile(
    WORD + rf"(?:(?P<place>{PLACE})|\s*\([^)\n]{{0,60}}\)|\s+yeh?)?"
    rf"(?P<link>{LINK})(?:\s+(?:now|still|also|actually))?\s*(?=(?P<value>{QUOTED}|\S+))",
    re.IGNORECASE,
)

# Rule 2: "password 123456", "password(123456)", "changed the password to 123456",
# "password 'rocky'" and "password rocky hai". Email addresses are left to their own detector.
# The checks look at 100 characters at most, which keeps very long text fast.
RIGHT_AFTER = re.compile(
    WORD + r"(?:\s+(?:to|as))?[\s(-]+(?![^\s@]{1,100}@[^\s@]{1,100}\.[a-z])"
    rf"(?=(?P<value>{QUOTED}|(?=\S{{0,100}}(?:[0-9@#$%^&*]|!\w))\S{{4,}}"
    r"|\S{1,100}(?=\s+(?:hai|h)\b)))",
    re.IGNORECASE,
)

# Rule 3. The value must start a statement, because "the problem is my password" has the same
# shape as "rocky is my password".
STATEMENT = (
    r"(?:^|[.,;:!?]\s+|\b(?:and|but|so|think|use|set|keep|aur|ki)\s+)"
    rf"(?P<value>{QUOTED}|\S+)"
)
BEFORE = (
    # "rocky is my password", "use rocky as the wifi password", not "X is my password manager"
    re.compile(
        STATEMENT + r"(?=\s+(?:(?:is|was|as)\s+(?:my|our|your|the)|as(?:\s+a)?)(?:\s+\w+){0,2}?"
        rf"\s+{WORD}(?!\s+(?:manager|reset|change|policy|hint|field|page|generator)\b))",
        re.IGNORECASE | re.MULTILINE,
    ),
    # "rocky mera password hai"
    re.compile(
        STATEMENT + r"(?=\s+mer[ae](?:\s+\w+){0,2}?"
        rf"\s+{WORD}\s+(?:hai|tha)\s*(?:$|[.,;!?]))",
        re.IGNORECASE | re.MULTILINE,
    ),
)

# Rule 4 looks at one piece of text at a time. Web addresses and file names are matched first
# and have no "value", so they are skipped.
PIECE = re.compile(
    r"(?<!\S)\S*(?:://|\.[A-Za-z]{2,4}(?![A-Za-z]))\S*"
    r"|(?P<value>[^\s\"'`()\[\]{}<>,;:=]+)"
)
# Next to a value that looks like a password, the short forms are clear enough too.
NEAR_WORD = re.compile(WORD + r"|\b(?:pass|pw)\b", re.IGNORECASE)
AFTER_USERNAME = re.compile(
    r"\b(?:user\s?name|user\s?id|user|login|id)\W*(?:is|hai)?\W*$", re.IGNORECASE
)
PRODUCT_NAME = re.compile(r"(?:office|microsoft|windows)[0-9]", re.IGNORECASE)

# Loose wording gets a low score, so that a phone or email match wins. In "I forgot my password"
# followed by "9876543210" on the next line, the number is a phone number.
SURE, UNSURE = 0.99, 0.7

# What follows "password =" in program code or a web address: input(...), $_POST[...],
# ${NAME}, <your-password>, user.password, confirmPassword, //example.com
CODE = re.compile(
    r"\$?[A-Za-z_.]{3,}[(\[]|\$?\{|<\w|\w+[._](?:pass|pwd)|[a-z]+Password|//"
)

# Words that often stand where a password would, as in "password is wrong".
ORDINARY_WORDS = frozenset(
    """a an the my your this that it it's its what where which who how why when here there not no
    now still also always never either maybe probably being like too very so in on at for to one
    about almost only same different new old wrong incorrect correct invalid valid weak weaker
    strong stronger good bad fine easy hard long longer short shorter safe secure simple common
    unique important missing empty blank visible case confidential private working reset set
    sent forgotten lost problem issue username email written known shown displayed given hidden
    broken expired required needed used saved stored changed updated shared asked accepted
    rejected blocked locked encrypted hashed protected leaked hacked
    kya galat sahi yaad pata nahi nahin wahi yahi naya purana alag bhi ye yeh mera rakha diya
    kiya liya badla banaya bheja bataya hota lagta khulta milta aata chalta banta badalna dalna
    lagana batana hatana
    str string text int none null true false return if await sha1 sha256 sha512 md5 bcrypt
    argon2""".split()
)


def find(text: str) -> list[Match]:
    matches = []
    for found in AFTER_LINK.finditer(text):
        # "password for my email: x" may be naming the email, not giving the password. And "hai"
        # often ends a sentence: "rocky mera password hai, 98765 43210 mera number hai".
        link = found["link"].strip().lower()
        is_loose = link in ("hai", "h") or (found["place"] and not link[0].isalpha())
        matches += _match(found, UNSURE if is_loose else SURE)
    for found in RIGHT_AFTER.finditer(text):
        matches += _match(found, UNSURE)
    for pattern in BEFORE:
        for found in pattern.finditer(text):
            matches += _match(found, SURE)
    for found in PIECE.finditer(text):
        if found["value"] and _stands_out(text, found):
            matches += _match(found, UNSURE)
    return matches + _find_repeats(text, matches)


def looks_like_a_password(value: str) -> bool:
    """True for Rocky@123, rocky123 and xK9mP2vL, but not for Windows11 or 22-12-2024."""
    if not 6 <= len(value) <= 100 or value[0] in "@#" or PRODUCT_NAME.match(value):
        return False
    letter_and_digit = re.search("[A-Za-z]", value) and re.search("[0-9]", value)
    symbol_inside = re.search(r"[A-Za-z0-9]\S*[@#$%^&*!?+]\S*[A-Za-z0-9]", value)
    word_and_number = re.search("[A-Za-z]{2}[a-z]", value) and re.search("[0-9]{3}", value)
    return bool(
        letter_and_digit and (symbol_inside or word_and_number or looks_random(value))
    )


def _stands_out(text: str, found: re.Match[str]) -> bool:
    """Rule 4: it looks like a password, the word is near or inside it, and it is no username."""
    start, end = found.span()
    if not looks_like_a_password(found["value"]):
        return False
    if AFTER_USERNAME.search(text[max(0, start - 20) : start]):
        return False
    return bool(NEAR_WORD.search(found["value"])) or word_is_nearby(NEAR_WORD, text, start, end)


def _match(found: re.Match[str], confidence: float) -> list[Match]:
    """Leave out quotes and closing punctuation, and skip ordinary words and program code."""
    is_quoted = found["value"][0] in "\"'"
    value = found["value"].lstrip("\"'")
    start = found.end("value") - len(value)
    value = value.rstrip("\"'.,;?)]}")
    is_ordinary = value.lower() in ORDINARY_WORDS and not is_quoted
    if is_ordinary or CODE.match(value) or not re.search(r"\w", value):
        return []
    return [Match("PASSWORD", start, start + len(value), confidence, "password_words")]


def _find_repeats(text: str, matches: list[Match]) -> list[Match]:
    """The same password may come up again in the message, far away from the word."""
    values = {text[m.start : m.end] for m in matches}
    return [
        Match("PASSWORD", *again.span(), UNSURE, "password_repeated")
        for value in values
        if re.search("[0-9@#$%^&*]", value)
        for again in re.finditer(rf"(?<![A-Za-z0-9]){re.escape(value)}(?![A-Za-z0-9])", text)
    ]
