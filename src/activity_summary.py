"""Streaming descriptive summaries for nonnegative integer activity counts.

This module does not interpret activity as steps, sleep, or a clinical outcome.
Missing/invalid observations must be handled under an explicit upstream policy.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from numbers import Integral


@dataclass(frozen=True, slots=True)
class ActivitySummary:
    count: int
    total: int
    minimum: int
    maximum: int
    mean: float
    zero_count: int


def summarize_activity(values: Iterable[int]) -> ActivitySummary:
    """Return a one-pass summary without materializing the input.

    Raise ValueError for empty input or negative counts, TypeError for noninteger
    values (including booleans and missing values). Zero is a valid observation.
    Integer totals are exact; the mean uses floating-point division.
    Time complexity is O(n); a fixed number of accumulators is retained.
    """
    count = total = zero_count = 0
    minimum = maximum = None
    for position, raw in enumerate(values):
        if isinstance(raw, bool) or not isinstance(raw, Integral):
            raise TypeError(f"Observation {position} must be an integer count")
        value = int(raw)
        if value < 0:
            raise ValueError(f"Observation {position} must be nonnegative")
        count += 1
        total += value
        zero_count += value == 0
        minimum = value if minimum is None else min(minimum, value)
        maximum = value if maximum is None else max(maximum, value)
    if minimum is None or maximum is None:
        raise ValueError("At least one valid observation is required")
    return ActivitySummary(count, total, minimum, maximum, total / count, zero_count)
