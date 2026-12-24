"""Synthetic-only dashboard boundary. No file, network or user-data input."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from io import StringIO
from random import Random
from statistics import mean
from src.activity_csv import iter_observations
from src.participant_summary import summarize_participant

SEED = 42
DAYS = 7
PARTICIPANTS = 12
START = datetime(2025, 1, 1)
COHORTS = ('Pattern A', 'Pattern B')

@dataclass(frozen=True)
class ParticipantView:
    identifier: str
    cohort: str
    observed_minutes: int
    expected_minutes: int
    complete_days: int
    mean_activity: float | None
    zero_fraction: float | None
    daily: tuple
    hourly: tuple

    @property
    def coverage(self):
        return self.observed_minutes / self.expected_minutes


def _recording(index):
    rng = Random(SEED + index)
    csv = StringIO()
    csv.write('timestamp,date,activity\n')
    for minute in range(DAYS * 1440):
        day, offset = divmod(minute, 1440)
        hour = offset // 60
        # Deliberately fabricated missing blocks, not a model of human wear.
        if (index % 4 == 0 and day == 3) or (index % 3 == 0 and day == 2 and 8 <= hour < 12):
            continue
        # Include one participant with no complete days for eligibility testing.
        if index == PARTICIPANTS - 1 and hour == 12:
            continue
        t = START + timedelta(minutes=minute)
        level = 35 if 7 <= hour < 22 else 3
        if index >= PARTICIPANTS // 2 and 10 <= hour < 17:
            level += 12
        value = max(0, level + rng.randint(-7, 7) + index % 4)
        csv.write(f'{t:%Y-%m-%d %H:%M:%S},{t:%Y-%m-%d},{value}\n')
    csv.seek(0)
    return csv


def build_demo():
    """Fixed generated cohort; call upstream parser and complete-day summary."""
    views = []
    for index in range(PARTICIPANTS):
        stream = _recording(index)
        summary = summarize_participant(stream)
        stream.seek(0)
        bins = [[] for _ in range(DAYS * 24)]
        for t, value in iter_observations(stream):
            hour = int((t - START).total_seconds() // 3600)
            bins[hour].append(value)
        hourly = tuple((START + timedelta(hours=h), mean(v) if v else None, len(v))
                       for h, v in enumerate(bins))
        daily = tuple((START.date() + timedelta(days=d),
                       sum(len(v) for v in bins[d*24:(d+1)*24]),
                       mean(flat) if (flat := [x for v in bins[d*24:(d+1)*24] for x in v]) else None)
                      for d in range(DAYS))
        if sum(n for _, n, _ in daily) != summary.observed_minutes:
            raise RuntimeError('Coverage reconciliation failed')
        views.append(ParticipantView(f'SYN-{index+1:03d}', COHORTS[index >= PARTICIPANTS//2],
                                    summary.observed_minutes, DAYS*1440, summary.complete_days,
                                    summary.mean_activity, summary.zero_fraction, daily, hourly))
    return tuple(views)


def select_views(views, cohort='All', minimum_coverage=0.0):
    if cohort not in ('All', *COHORTS) or not 0 <= minimum_coverage <= 1:
        raise ValueError('Invalid filter')
    return tuple(v for v in views if (cohort == 'All' or v.cohort == cohort)
                 and v.coverage >= minimum_coverage)


def overview(views):
    eligible = [v.mean_activity for v in views if v.mean_activity is not None]
    expected = sum(v.expected_minutes for v in views)
    observed = sum(v.observed_minutes for v in views)
    return {'participants': len(views), 'eligible': len(eligible),
            'observed_minutes': observed, 'expected_minutes': expected,
            'missing_minutes': expected - observed,
            'coverage': observed / expected if expected else None,
            'mean_activity': mean(eligible) if eligible else None}
