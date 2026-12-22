"""The web app. Start it from the backend folder with:

.venv/bin/uvicorn app.main:app --reload --reload-dir app
"""

from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api import mask
from app.core.safe_log import log_error
from app.masking.mask import MaskingError

app = FastAPI(
    title="AI Privacy Gateway",
    # FastAPI can send errors, including their text, to monitoring services. The text could
    # contain a private message, so every part of that is off.
    telemetry={"tracing": False, "metrics": False, "logs": False, "auto_configure": False},
)
app.include_router(mask.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.exception_handler(MaskingError)
def block_message(request: Request, error: MaskingError) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, status_code=500)


@app.exception_handler(RequestValidationError)
def explain_bad_input(request: Request, error: RequestValidationError) -> JSONResponse:
    """FastAPI's own version repeats the whole message inside the error. This one does not."""
    problems = [{key: problem[key] for key in ("type", "loc", "msg")} for problem in error.errors()]
    return JSONResponse({"detail": problems}, status_code=422)


@app.middleware("http")
async def hide_unexpected_errors(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Without this, the server writes the text of an unexpected error to the log."""
    try:
        return await call_next(request)
    except Exception as error:
        log_error(error)
        detail = "Something went wrong on our side. Your message was not processed."
        return JSONResponse({"detail": detail}, status_code=500)
