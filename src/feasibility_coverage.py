"""Private timestamp-only coverage checks; no activity values."""
from collections import Counter
from dataclasses import dataclass
from typing import TextIO

from src.feasibility_input import iter_timestamps


@dataclass(frozen=True)
class Coverage:
    observed_minutes: int
    calendar_span_days: int
    observed_dates: int
    absent_interior_dates: int
    complete_dates: int
    partial_boundary_dates: int
    relaxed_eligible_dates: int
    primary_eligible: bool
    seven_day_eligible: bool
    window_days: int
    window_complete_dates: int
    window_eligible: bool


def assess_coverage(stream: TextIO, *, window_days: int) -> Coverage:
    """Apply historical coverage rules and an explicitly chosen strict window.

    The first complete calendar date anchors the window. Missing dates count
    against eligibility; later complete dates cannot replace them.
    The window length is a caller policy, not a recommended human-data choice.
    """
    if type(window_days) is not int or window_days < 1:
        raise ValueError("Window length must be a positive integer")
    counts = Counter(t.date().toordinal() for t in iter_timestamps(stream))
    first, last = min(counts), max(counts)
    complete = {day for day, n in counts.items() if n == 1440}
    boundary = {first, last}
    relaxed = sum(n == 1440 or (day not in boundary and n >= 1296)
                  for day, n in counts.items())
    anchor = min(complete) if complete else None
    window_complete = (sum(anchor <= day < anchor + window_days
                           for day in complete)
                       if anchor is not None else 0)
    return Coverage(
        observed_minutes=sum(counts.values()),
        calendar_span_days=last - first + 1,
        observed_dates=len(counts),
        absent_interior_dates=last - first + 1 - len(counts),
        complete_dates=len(complete),
        partial_boundary_dates=sum(counts[day] < 1440 for day in boundary),
        relaxed_eligible_dates=relaxed,
        primary_eligible=bool(complete),
        seven_day_eligible=len(complete) >= 7,
        window_days=window_days,
        window_complete_dates=window_complete,
        window_eligible=window_complete == window_days,
    )
