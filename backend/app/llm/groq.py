"""Talks to Groq, following https://console.groq.com/docs/api-reference#chat-create"""

import re

import httpx

from app.llm.base import SYSTEM_PROMPT, LLMError, Message

URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "openai/gpt-oss-120b"

HINTS = {
    401: "Check LLM_API_KEY in .env.",
    403: "Groq blocks some networks, so switch off any VPN.",
    413: "This chat is too long for your Groq plan, so start a new one.",
    429: "The limit of your Groq plan is reached, so wait a little.",
}

# The AI often misspells this one label, as in [AADHAR_1] or [AADHAHRA_1], and then the number would
# not come back. No other label is made of only these four letters.
ANY_AADHAAR = re.compile(r"\[[ADHR]+_(\d+)\]")


class GroqLLM:
    def __init__(self, api_key: str, transport: httpx.BaseTransport | None = None) -> None:
        # The tests pass a transport, to look at the request without sending it. The normal one uses
        # IPv4 only: some networks offer IPv6 addresses that lead nowhere, and httpx waits for them.
        self._client = httpx.Client(
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=30,
            transport=transport or httpx.HTTPTransport(local_address="0.0.0.0"),
        )

    def reply(self, messages: list[Message]) -> str:
        body = {
            "model": MODEL,
            "messages": [{"role": "system", "content": SYSTEM_PROMPT}, *messages],
            "max_completion_tokens": 2048,
            # This model thinks before it answers. With "low" it made up labels and ignored rules.
            "reasoning_effort": "medium",
            "include_reasoning": False,
        }
        # Every error is replaced by our own words, because Groq's text could repeat the prompt.
        try:
            response = self._client.post(URL, json=body)
        except httpx.HTTPError:
            raise LLMError("Groq could not be reached.") from None
        if response.status_code != 200:
            hint = HINTS.get(response.status_code, "")
            raise LLMError(f"Groq answered with error {response.status_code}. {hint}".strip())
        try:
            text = response.json()["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError):
            raise LLMError("Groq sent an answer in an unexpected form.") from None
        if not text:
            raise LLMError("Groq sent an empty answer.")
        return ANY_AADHAAR.sub(r"[AADHAAR_\1]", text)
