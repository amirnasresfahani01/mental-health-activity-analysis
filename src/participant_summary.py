"""Provisional participant-level aggregation for synthetic minute recordings.

One stream is one participant. Only complete naive calendar days enter the
primary participant mean. No sleep, clinical or causal interpretation.
"""
from dataclasses import dataclass
from itertools import groupby
from statistics import mean
from collections.abc import Iterable
from typing import TextIO

from src.activity_csv import iter_observations
from src.activity_summary import summarize_activity

MINUTES_PER_DAY = 1440


@dataclass(frozen=True, slots=True)
class ParticipantSummary:
    observed_days: int
    absent_calendar_days: int
    complete_days: int
    incomplete_days: int
    observed_minutes: int
    included_minutes: int
    mean_activity: float | None
    zero_fraction: float | None


def summarize_participant(
    stream: TextIO, *, minimum_complete_days: int = 1
) -> ParticipantSummary:
    """Fully validate a recording and include only 1440-observation days.

    A recording below the minimum retains coverage counts but has no mean or
    zero fraction. The minimum defaults to one complete day.

    Missing entire calendar days are reported separately, not imputed. Calendar
    dates are naive: the policy must be reviewed for DST and device clock rules
    before real analysis. Unique, sorted, minute-aligned observations are
    guaranteed by the upstream iterator, so count 1440 implies a complete day.
    """
    if type(minimum_complete_days) is not int or minimum_complete_days < 1:
        raise ValueError("minimum_complete_days must be a positive integer")
    observed_days = complete_days = observed_minutes = 0
    absent_days = included_total = included_zeros = 0
    previous_day = None
    for day, rows in groupby(iter_observations(stream), key=lambda row: row[0].date()):
        stats = summarize_activity(value for _, value in rows)
        observed_days += 1
        observed_minutes += stats.count
        if previous_day is not None:
            absent_days += (day - previous_day).days - 1
        previous_day = day
        if stats.count == MINUTES_PER_DAY:
            complete_days += 1
            included_total += stats.total
            included_zeros += stats.zero_count
    included_minutes = complete_days * MINUTES_PER_DAY
    eligible = complete_days >= minimum_complete_days
    return ParticipantSummary(
        observed_days, absent_days, complete_days, observed_days - complete_days,
        observed_minutes, included_minutes,
        included_total / included_minutes if eligible else None,
        included_zeros / included_minutes if eligible else None,
    )


@dataclass(frozen=True, slots=True)
class GroupSummary:
    participants_received: int
    participants_included: int
    participants_excluded: int
    participant_mean_activity: float | None


def summarize_group(participants: Iterable[tuple[str, ParticipantSummary]]) -> GroupSummary:
    """Weight each eligible participant equally, not by recorded minutes.

    IDs must be unique within the group. The caller must enforce disjoint IDs
    between groups and verify cohort membership before using human data.
    No inferential test or clinical prediction is made.
    """
    seen: set[str] = set()
    eligible: list[float] = []
    for identifier, summary in participants:
        if not isinstance(identifier, str) or not identifier.strip():
            raise ValueError('Participant identifier must be nonempty')
        if identifier in seen:
            raise ValueError('Duplicate participant identifier')
        seen.add(identifier)
        if summary.mean_activity is not None:
            eligible.append(summary.mean_activity)
    return GroupSummary(len(seen), len(eligible), len(seen) - len(eligible),
                        mean(eligible) if eligible else None)
