"""The web app. Start it from the backend folder with:

.venv/bin/uvicorn app.main:app --port 8010 --reload --reload-dir app
"""

from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api import admin, auth, chat, conversations, mask
from app.core.crypto import make_key
from app.core.safe_log import log_error, logger
from app.core.settings import is_local, load_env_file
from app.db.engine import check_database
from app.detection.names import load_model, minimum_confidence
from app.llm.base import LLMError
from app.llm.choose import get_llm
from app.masking.mask import MaskingError

load_env_file()

# The page after "npm run build". The Dockerfile does that. While developing, Vite shows the page.
PAGE = Path(__file__).resolve().parents[2] / "frontend" / "dist"

# What the browser may do with our page. Even if an attacker got code into it, the browser would not
# run it, and other websites cannot show our page inside theirs.
SAFETY_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'; "
    "base-uri 'none'; form-action 'self'",
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
}


@asynccontextmanager
async def check_settings(app: FastAPI) -> AsyncIterator[None]:
    """Stop the app right at the start, with a clear message, if something is not set up."""
    get_llm()
    make_key("check")
    minimum_confidence()
    load_model()
    check_database()
    yield


app = FastAPI(
    title="AI Privacy Gateway",
    lifespan=check_settings,
    max_body_size=100_000,  # bytes. The longest message that we allow needs at most 60,000
    # The pages with the docs need this file. They load scripts from another website, so the file is
    # only there while developing, and the pages are, too.
    openapi_url="/openapi.json" if is_local() else None,
    # FastAPI can send errors, including their text, to monitoring services. The text could
    # contain a private message, so every part of that is off.
    telemetry={"tracing": False, "metrics": False, "logs": False, "auto_configure": False},
)
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(mask.router)
app.include_router(chat.router)
app.include_router(conversations.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.exception_handler(MaskingError)
def block_message(request: Request, error: MaskingError) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, status_code=500)


@app.exception_handler(LLMError)
def ai_did_not_answer(request: Request, error: LLMError) -> JSONResponse:
    logger.error("%s", error)  # these are our own words, so they are safe to log
    detail = "The AI did not answer. Please try again in a minute."  # its free plan has a limit
    return JSONResponse({"detail": detail}, status_code=502)


@app.exception_handler(RequestValidationError)
def explain_bad_input(request: Request, error: RequestValidationError) -> JSONResponse:
    """FastAPI's own version repeats the whole message inside the error. This one does not."""
    problems = [{key: problem[key] for key in ("type", "loc", "msg")} for problem in error.errors()]
    return JSONResponse({"detail": problems}, status_code=422)


@app.middleware("http")
async def protect(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Keep the text of unexpected errors out of the log, and add the safety headers."""
    try:
        response = await call_next(request)
    except Exception as error:
        log_error(error)
        detail = "Something went wrong on our side. Your message was not processed."
        response = JSONResponse({"detail": detail}, status_code=500)
    if request.url.path != "/docs":
        response.headers.update(SAFETY_HEADERS)
    # Answers can hold real values, so no browser may keep them. It may keep a page, but has to ask each
    # time if it is still the newest: an old page looks for files that a new version no longer has.
    is_answer = request.url.path.startswith("/api/")
    response.headers["Cache-Control"] = "no-store" if is_answer else "no-cache"
    return response


# This comes last, because it answers every address that nothing above has answered.
if PAGE.exists():
    app.mount("/", StaticFiles(directory=PAGE, html=True))
