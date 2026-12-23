"""Check the marks of the test messages by hand, on a page in the browser.

From the ml folder:   ../backend/.venv/bin/python evaluate/check_messages.py
Then open http://localhost:8020

The page never shows what any system found, so your check stays fair. Every click is saved at once,
so you can close the page and go on later.
"""

from pathlib import Path
from threading import Lock

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from messages import MARK, load, problems, save

GOAL = 100  # the messages are in random order, so the first 100 stand for all of them
PAGE = Path(__file__).with_name("check_page.html")

app = FastAPI()
lock = Lock()  # two quick clicks must not overwrite each other


class Answer(BaseModel):
    corrected: str | None = None  # left out if everything is marked right


@app.get("/")
def page() -> FileResponse:
    return FileResponse(PAGE)


@app.get("/messages")
def messages() -> list[dict]:
    return [for_the_page(message) for message in load()[:GOAL]]


@app.post("/messages/{number}")
def save_answer(number: int, answer: Answer) -> dict:
    with lock:
        everything = load()
        message = next((m for m in everything[:GOAL] if m["id"] == number), None)
        if message is None:
            raise HTTPException(404, "There is no such message.")
        if answer.corrected is not None and answer.corrected != message["message"]:
            wrong = problems(answer.corrected) if answer.corrected.strip() else ["it is empty"]
            if wrong:
                raise HTTPException(422, "; ".join(wrong))
            message.update(message=answer.corrected, changed=True)
        message["checked"] = True
        save(everything)
    return for_the_page(message)


def for_the_page(message: dict) -> dict:
    """Cut the text at its marks, so that the page can put the private parts in colour."""
    text = message["message"].replace("~~", "")
    pieces, position = [], 0
    for mark in MARK.finditer(text):
        pieces += [{"text": text[position : mark.start()]}, {"text": mark[2], "type": mark[1]}]
        position = mark.end()
    return {
        "id": message["id"],
        "message": message["message"],
        "checked": message["checked"],
        "changed": message.get("changed", False),
        "pieces": [*pieces, {"text": text[position:]}],
    }


if __name__ == "__main__":
    print("Open http://localhost:8020 to check the messages. Ctrl+C stops it.")
    uvicorn.run(app, host="127.0.0.1", port=8020, log_level="warning")
