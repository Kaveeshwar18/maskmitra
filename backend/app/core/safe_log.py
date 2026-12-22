"""Writes errors to the log without their text."""

import logging
import traceback
from pathlib import Path

logger = logging.getLogger("privacy_gateway")


def log_error(error: Exception) -> None:
    """Log the kind of error and where it happened, never its text.

    The text could contain a private message, as in "cannot read: My PAN is ...".
    """
    place = traceback.extract_tb(error.__traceback__)[-1]
    file_name = Path(place.filename).name
    logger.error("%s in %s, line %s", type(error).__name__, file_name, place.lineno)
