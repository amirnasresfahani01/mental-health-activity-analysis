"""Synthetic hourly interdaily stability and intradaily variability."""
from dataclasses import dataclass
from itertools import groupby
from math import fsum
from typing import TextIO

from src.activity_csv import iter_observations


@dataclass(frozen=True, slots=True)
class ActivityStability:
    observed_days: int
    complete_days: int
    contiguous_complete_days: int
    interdaily_stability: float | None
    intradaily_variability: float | None


def longest_complete_run(stream: TextIO) -> tuple[int, int, list[tuple[int, ...]]]:
    """Return observed days, complete days and earliest longest complete run."""
    observed = complete = 0
    best, current = [], []
    previous = None
    for day, rows in groupby(iter_observations(stream), key=lambda row: row[0].date()):
        observed += 1
        totals = [0] * 24
        count = 0
        for stamp, value in rows:
            totals[stamp.hour] += value
            count += 1
        if count != 1440:
            current = []
            previous = None
            continue
        complete += 1
        if previous is None or (day - previous).days != 1:
            current = []
        current.append(tuple(totals))
        previous = day
        if len(current) > len(best):
            best = current
    return observed, complete, best


def extract_stability(stream: TextIO, *, minimum_days: int = 2) -> ActivityStability:
    """Use the longest contiguous run of complete naive calendar days.

    Ties select the earliest run. No gaps are bridged or imputed. Metrics
    use hourly means; constant profiles and insufficient coverage yield None.
    This is a synthetic prototype, not a validated human-data protocol.
    """
    if type(minimum_days) is not int or minimum_days < 2:
        raise ValueError("minimum_days must be an integer of at least two")
    observed, complete, best = longest_complete_run(stream)
    return stability_from_run(observed, complete, best, minimum_days=minimum_days)


def stability_from_run(observed, complete, best, *, minimum_days):
    """Compute features from an internally validated contiguous hourly run."""
    d = len(best)
    if d < minimum_days:
        return ActivityStability(observed, complete, d, None, None)
    # Hourly totals differ from means by a common factor of 60, which
    # cancels from both ratios. Scale first to limit floating overflow.
    scale = max(max(row) for row in best)
    if not scale:
        return ActivityStability(observed, complete, d, None, None)
    values = [v / scale for row in best for v in row]
    n = len(values)
    overall = fsum(values) / n
    ss = fsum((v - overall) ** 2 for v in values)
    if not ss:
        return ActivityStability(observed, complete, d, None, None)
    profile = [fsum(values[h::24]) / d for h in range(24)]
    is_value = d * fsum((v - overall) ** 2 for v in profile) / ss
    iv_value = n * fsum((b - a) ** 2 for a, b in zip(values, values[1:])) / ((n - 1) * ss)
    return ActivityStability(observed, complete, d, min(1.0, is_value), iv_value)
