"""Deterministic recurring-task scheduling extracted from TIZIM's task workflow."""

from calendar import monthrange
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Literal

Cadence = Literal["weekly", "monthly", "month_end"]


@dataclass(frozen=True)
class Occurrence:
    """A due time, its series-local period key, and its frozen closure policy."""

    deadline: datetime
    period_key: str
    grace_days: int

    def eligible_for_automatic_closure(
        self,
        now: datetime,
        *,
        pending: bool = True,
        awaiting_review: bool = False,
        extension_pending: bool = False,
    ) -> bool:
        """Whether to close an unresolved occurrence, not proof of completion."""
        _require_local_time(now)
        return (
            pending
            and not awaiting_review
            and not extension_pending
            and now >= self.deadline + timedelta(days=self.grace_days)
        )


def _require_local_time(value: datetime) -> None:
    if value.tzinfo is not None:
        raise ValueError("Pass a naive datetime in the workspace's local time.")


def next_occurrence(now: datetime, cadence: Cadence, *, day: int | None = None) -> Occurrence:
    """Return the first due time strictly after now, using 18:00 local time.

    Weekly day is ISO 1 (Monday) through 7 (Sunday). Monthly day is 1–28.
    Month-end uses the actual last day and does not take a numeric day.
    """
    _require_local_time(now)
    if cadence not in ("weekly", "monthly", "month_end"):
        raise ValueError("Cadence must be weekly, monthly, or month_end.")
    if day is not None and type(day) is not int:
        raise ValueError("Day must be an integer.")

    today_at_six = now.replace(hour=18, minute=0, second=0, microsecond=0)
    if cadence == "weekly":
        weekday = 1 if day is None else day
        if not 1 <= weekday <= 7:
            raise ValueError("Weekly day must be 1 to 7 (Monday to Sunday).")
        deadline = today_at_six + timedelta(days=(weekday - now.isoweekday()) % 7)
        if deadline <= now:
            deadline += timedelta(days=7)
        iso = deadline.isocalendar()
        return Occurrence(deadline, f"{iso.year}-W{iso.week:02}", 3)

    if cadence == "month_end" and day is not None:
        raise ValueError("Month-end does not take a numeric day.")
    month_day = 1 if day is None else day
    if cadence == "monthly" and not 1 <= month_day <= 28:
        raise ValueError("Fixed monthly day must be 1 to 28; use month_end for the last day.")

    def due(year: int, month: int) -> datetime:
        last_day = monthrange(year, month)[1] if cadence == "month_end" else month_day
        return datetime(year, month, last_day, 18)

    deadline = due(now.year, now.month)
    if deadline <= now:
        year = now.year + (now.month == 12)
        month = now.month % 12 + 1
        deadline = due(year, month)
    return Occurrence(deadline, f"{deadline.year:04}-{deadline.month:02}", 15)
