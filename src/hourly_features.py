"""Streaming clock-hour activity summaries for synthetic recordings.

Naive recorded clock time is not a validated circadian phase or sleep measure.
"""
from dataclasses import dataclass
from itertools import groupby
from typing import TextIO

from src.activity_csv import iter_observations


@dataclass(frozen=True, slots=True)
class HourlyFeatures:
    observed_days: int
    complete_days: int
    absent_days: int
    included_minutes: int
    hourly_mean: tuple[float, ...] | None
    hourly_zero_fraction: tuple[float, ...] | None
    mean_activity: float | None


def extract_hourly_features(stream: TextIO, *, minimum_complete_days: int = 1) -> HourlyFeatures:
    """Use complete 1440-minute calendar days only, with bounded memory.

    All rows are validated, including excluded days. No interpolation,
    timezone conversion, or inference about wear or sleep is performed.
    """
    if type(minimum_complete_days) is not int or minimum_complete_days < 1:
        raise ValueError("minimum_complete_days must be a positive integer")
    totals, zeros = [0] * 24, [0] * 24
    observed = complete = absent = 0
    previous = None
    for day, rows in groupby(iter_observations(stream), key=lambda row: row[0].date()):
        observed += 1
        if previous is not None:
            absent += (day - previous).days - 1
        previous = day
        day_totals, day_zeros = [0] * 24, [0] * 24
        count = 0
        for stamp, value in rows:
            count += 1
            day_totals[stamp.hour] += value
            day_zeros[stamp.hour] += int(value == 0)
        if count == 1440:
            complete += 1
            for hour in range(24):
                totals[hour] += day_totals[hour]
                zeros[hour] += day_zeros[hour]
    minutes = complete * 1440
    if complete < minimum_complete_days:
        return HourlyFeatures(observed, complete, absent, minutes, None, None, None)
    denominator = complete * 60
    return HourlyFeatures(observed, complete, absent, minutes,
                          tuple(v / denominator for v in totals),
                          tuple(v / denominator for v in zeros),
                          sum(totals) / minutes)
