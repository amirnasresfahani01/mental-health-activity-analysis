"""Single-pass synthetic feature extraction; reference adapter is unchanged."""
from itertools import groupby
from typing import TextIO

from src.activity_csv import iter_observations
from src.integrated_features import SyntheticFeatures
from src.rest_activity import summarize_amplitude
from src.activity_stability import stability_from_run
from src.activity_autocorrelation import autocorrelation_from_run
from src.activity_spectrum import spectrum_from_run


def extract_features_single_pass(stream: TextIO) -> SyntheticFeatures:
    """Consume and validate one stream once, without seeking or imputation.

    Uses all complete days for descriptive features and the earliest longest
    contiguous complete run for temporal metrics. Retains hourly totals of
    the best and current runs, not minute records. Requires NumPy.
    Unlike the reference adapter, consumes the stream to EOF.
    """
    observed = complete = zeros = 0
    totals = [0] * 24
    best, current = [], []
    previous = None
    for day, rows in groupby(iter_observations(stream), key=lambda row: row[0].date()):
        observed += 1
        day_totals = [0] * 24
        count = day_zeros = 0
        for stamp, value in rows:
            count += 1
            day_totals[stamp.hour] += value
            day_zeros += int(value == 0)
        if count != 1440:
            current = []
            previous = None
            continue
        complete += 1
        zeros += day_zeros
        for hour in range(24):
            totals[hour] += day_totals[hour]
        if previous is None or (day - previous).days != 1:
            current = []
        current.append(tuple(day_totals))
        previous = day
        if len(current) > len(best):
            best = current
    minutes = complete * 1440
    amplitude = summarize_amplitude(tuple(v / (60 * complete) for v in totals)) if complete else None
    stability = stability_from_run(observed, complete, best, minimum_days=2)
    acf = dict(autocorrelation_from_run(observed, complete, best, lags=(1, 24), minimum_days=2).correlations)
    spectrum = spectrum_from_run(observed, complete, best, minimum_days=3)
    return SyntheticFeatures(
        observed, complete, len(best), minutes,
        sum(totals) / minutes if minutes else None,
        zeros / minutes if minutes else None,
        amplitude.m10 if amplitude else None,
        amplitude.l5 if amplitude else None,
        amplitude.relative_amplitude if amplitude else None,
        stability.interdaily_stability, stability.intradaily_variability,
        acf[1], acf[24], spectrum.dominant_period_hours, spectrum.daily_bin_power_fraction,
    )
