"""GET /api/admin/stats: numbers for admins, never messages or private values."""

from collections import Counter
from datetime import date, datetime, timedelta, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from app.api.auth import only_admins
from app.db.engine import open_session
from app.db.stats import items_by_day_and_type, messages_by_day

INDIA = timezone(timedelta(hours=5, minutes=30))
MAX_DAYS = 366

# The check is on the router, so it also protects any address that is added here later.
router = APIRouter(prefix="/api/admin", dependencies=[Depends(only_admins)])


class DayCount(BaseModel):
    day: date
    messages: int
    items: int


class Stats(BaseModel):
    start: date
    end: date
    messages_checked: int
    items_hidden: int
    by_type: dict[str, int]
    by_day: list[DayCount]


@router.get("/stats")
def stats(
    start: date | None = None,
    end: date | None = None,
    data_type: Annotated[str | None, Query(alias="type", max_length=30)] = None,
) -> Stats:
    """Count from start to end, both included. Without dates, it is the last 30 days in India."""
    end = end or datetime.now(INDIA).date()
    start = start or end - timedelta(days=min(29, (end - date.min).days))
    days = (end - start).days + 1
    if not 1 <= days <= MAX_DAYS:
        raise HTTPException(422, f"Choose 1 to {MAX_DAYS} days, with the start before the end.")

    with open_session() as db:
        messages = messages_by_day(db, start, end)
        items = items_by_day_and_type(db, start, end, data_type)

    by_type: Counter[str] = Counter()
    items_by_day: Counter[date] = Counter()
    for day, found_type, count in items:
        by_type[found_type] += count
        items_by_day[day] += count

    all_days = [start + timedelta(days=number) for number in range(days)]  # quiet days are 0
    return Stats(
        start=start,
        end=end,
        messages_checked=sum(messages.values()),
        items_hidden=by_type.total(),
        by_type=dict(by_type.most_common()),
        by_day=[DayCount(day=d, messages=messages.get(d, 0), items=items_by_day[d]) for d in all_days],
    )
