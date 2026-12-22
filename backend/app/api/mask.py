"""POST /api/mask shows what the AI would see, without calling an AI."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.core.limits import MAX_MESSAGE_LENGTH, RateLimit
from app.masking.mask import mask
from app.masking.vault import Vault

limit = RateLimit(per_minute=60)
router = APIRouter(prefix="/api", dependencies=[Depends(limit)])


class MaskRequest(BaseModel):
    # repr=False keeps the message out of the log if this object is ever printed.
    text: str = Field(
        min_length=1,
        max_length=MAX_MESSAGE_LENGTH,
        repr=False,
        examples=["My PAN is ABCDE1234F"],
    )


class MaskResponse(BaseModel):
    masked_text: str
    types: list[str]


@router.post("/mask")
def mask_message(request: MaskRequest) -> MaskResponse:
    """Replace private data with labels, and list the types that were found."""
    # A new Vault for every request: nothing is remembered afterwards.
    masked_text, matches = mask(request.text, Vault())
    # TEXT is a label the user typed, not private data.
    types = {match.data_type for match in matches} - {"TEXT"}
    return MaskResponse(masked_text=masked_text, types=sorted(types))
