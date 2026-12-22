"""POST /api/mask shows what the AI would see, without calling an AI."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field, field_validator

from app.api.auth import current_user
from app.core.limits import MAX_MESSAGE_LENGTH
from app.masking.mask import mask, private_types
from app.masking.vault import Vault

router = APIRouter(prefix="/api", dependencies=[Depends(current_user)])


class MaskRequest(BaseModel):
    # repr=False keeps the message out of the log if this object is ever printed.
    text: str = Field(
        min_length=1,
        max_length=MAX_MESSAGE_LENGTH,
        repr=False,
        examples=["My PAN is ABCDE1234F"],
    )

    @field_validator("text")
    @classmethod
    def drop_null_characters(cls, text: str) -> str:
        """They are invisible, and the database cannot save them.

        They go before the detectors run. Removed later, they could turn "98765" and "43210"
        into one visible phone number.
        """
        return text.replace("\0", "")


class MaskResponse(BaseModel):
    masked_text: str
    types: list[str]


@router.post("/mask")
def mask_message(request: MaskRequest) -> MaskResponse:
    """Replace private data with labels, and list the types that were found."""
    # A new Vault for every request: nothing is remembered afterwards.
    masked_text, matches = mask(request.text, Vault())
    return MaskResponse(masked_text=masked_text, types=private_types(matches))
