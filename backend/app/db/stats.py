"""Counts for the admin dashboard. Nothing here reads a message, a title or a stored value."""

from collections.abc import Sequence
from datetime import date

from sqlalchemy import ColumnElement, Date, func, select
from sqlalchemy.orm import Session

from app.db.models import CheckedMessage, DetectionEvent


def _day(table: type[CheckedMessage] | type[DetectionEvent]) -> ColumnElement[date]:
    """The day in India. In plain UTC, a day would only begin at 5:30 in the morning."""
    return func.timezone("Asia/Kolkata", table.created_at).cast(Date)


def messages_by_day(db: Session, start: date, end: date) -> dict[date, int]:
    day = _day(CheckedMessage)
    rows = db.execute(select(day, func.count()).where(day.between(start, end)).group_by(day))
    return {day: count for day, count in rows}


def items_by_day_and_type(
    db: Session, start: date, end: date, data_type: str | None
) -> Sequence[tuple[date, str, int]]:
    day = _day(DetectionEvent)
    query = select(day, DetectionEvent.data_type, func.count()).where(day.between(start, end))
    if data_type:
        query = query.where(DetectionEvent.data_type == data_type)
    return [tuple(row) for row in db.execute(query.group_by(day, DetectionEvent.data_type))]
