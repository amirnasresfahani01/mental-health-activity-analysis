"""Hourly autocorrelation prototype for synthetic recordings."""
from dataclasses import dataclass
from math import fsum
from typing import TextIO

from src.activity_stability import longest_complete_run


@dataclass(frozen=True, slots=True)
class ActivityAutocorrelation:
    observed_days: int
    complete_days: int
    contiguous_complete_days: int
    correlations: tuple[tuple[int, float | None], ...]


def extract_autocorrelation(
    stream: TextIO, *, lags: tuple[int, ...] = (1, 24), minimum_days: int = 2
) -> ActivityAutocorrelation:
    """Global-mean normalized ACF on the earliest longest complete-day run.

    Lags are hours. Undefined values are None; no gaps are bridged.
    This synthetic prototype is not a frozen human-data analysis protocol.
    """
    if type(minimum_days) is not int or minimum_days < 2:
        raise ValueError("minimum_days must be an integer of at least two")
    if (not lags or any(type(k) is not int or k < 1 for k in lags)
            or len(set(lags)) != len(lags)):
        raise ValueError("lags must be distinct positive integers")
    observed, complete, run = longest_complete_run(stream)
    return autocorrelation_from_run(observed, complete, run, lags=lags, minimum_days=minimum_days)


def autocorrelation_from_run(observed, complete, run, *, lags, minimum_days):
    """Compute features from an internally validated contiguous hourly run."""
    days = len(run)
    values = []
    if days >= minimum_days:
        scale = max(max(row) for row in run)
        if scale:
            values = [value / scale for row in run for value in row]
    centered = []
    if values:
        mean = fsum(values) / len(values)
        centered = [value - mean for value in values]
    denominator = fsum(value * value for value in centered)
    correlations = []
    for lag in lags:
        value = None
        if denominator and lag < len(centered):
            value = fsum(a * b for a, b in zip(centered, centered[lag:])) / denominator
            value = max(-1.0, min(1.0, value))
        correlations.append((lag, value))
    return ActivityAutocorrelation(observed, complete, days, tuple(correlations))
