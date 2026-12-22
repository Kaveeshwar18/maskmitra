"""Finds API keys and tokens. They are removed for good and never stored."""

import re

from app.detection.base import Match, looks_random, word_is_nearby

KNOWN_FORMATS = re.compile(
    r"""(?<![A-Za-z0-9])(?:
        (?:AKIA|ASIA)[A-Z0-9]{16,}             # AWS
      | gh[pousr]_[A-Za-z0-9]{20,}             # GitHub
      | github_pat_\w{20,}                     # GitHub, newer style
      | sk-[\w-]{20,}                          # OpenAI and Anthropic
      | AIza[\w-]{30,}                         # Google
      | xox[a-z]-[\w-]{10,}                    # Slack
      | (?:[sr]k|rzp)_(?:live|test)_\w{14,}    # Stripe and Razorpay
      | (?<![\w-])eyJ[\w-]+\.[\w-]+\.[\w-]+    # JWT login token
    )""",
    re.VERBOSE,
)

LONG_STRING = re.compile(r"(?<![\w+/.-])[\w+/.-]{15,}[\w+/-]={0,2}")
KEY_WORDS = re.compile(r"key|token|secret|credential|bearer", re.IGNORECASE)


def find(text: str) -> list[Match]:
    matches = [
        Match("API_KEY", *found.span(), 0.99, "api_key_format")
        for found in KNOWN_FORMATS.finditer(text)
    ]
    for found in LONG_STRING.finditer(text):
        if looks_random(found[0]) and word_is_nearby(KEY_WORDS, text, *found.span()):
            matches.append(Match("API_KEY", *found.span(), 0.99, "api_key_nearby_word"))
    return matches
