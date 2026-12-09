"""Integrated synthetic feature vector with explicit coverage semantics."""
from dataclasses import dataclass
from typing import TextIO

from src.participant_summary import summarize_participant
from src.hourly_features import extract_hourly_features
from src.rest_activity import summarize_amplitude
from src.activity_stability import extract_stability
from src.activity_autocorrelation import extract_autocorrelation
from src.activity_spectrum import extract_spectrum


@dataclass(frozen=True, slots=True)
class SyntheticFeatures:
    observed_days: int
    complete_days: int
    contiguous_complete_days: int
    included_minutes: int
    mean_activity: float | None
    zero_fraction: float | None
    m10: float | None
    l5: float | None
    relative_amplitude: float | None
    interdaily_stability: float | None
    intradaily_variability: float | None
    acf_1h: float | None
    acf_24h: float | None
    dominant_period_hours: float | None
    daily_bin_power_fraction: float | None


def extract_features(stream: TextIO) -> SyntheticFeatures:
    """Extract one synthetic recording's features from a seekable text stream.

    Descriptive features use all complete days (minimum one); stability and
    ACF use the earliest longest complete run (minimum two); FFT uses the
    same run (minimum three). No imputation or cohort labels are included.
    Reuses existing implementations; requires the locked NumPy environment.
    The input is rewound to its original position even on failure.
    """
    if not stream.seekable():
        raise ValueError("A seekable text stream is required")
    start = stream.tell()
    try:
        summary = summarize_participant(stream)
        stream.seek(start)
        hourly = extract_hourly_features(stream)
        amplitude = (summarize_amplitude(hourly.hourly_mean)
                     if hourly.hourly_mean is not None else None)
        stream.seek(start)
        stability = extract_stability(stream)
        stream.seek(start)
        acf = extract_autocorrelation(stream)
        stream.seek(start)
        spectrum = extract_spectrum(stream)
        coverage = (summary.observed_days, summary.complete_days)
        if any((r.observed_days, r.complete_days) != coverage
               for r in (hourly, stability, acf, spectrum)):
            raise ValueError("Inconsistent recording coverage across passes")
        if not (stability.contiguous_complete_days == acf.contiguous_complete_days
                == spectrum.contiguous_complete_days):
            raise ValueError("Inconsistent contiguous coverage across passes")
        correlations = dict(acf.correlations)
        return SyntheticFeatures(
            *coverage, stability.contiguous_complete_days, summary.included_minutes,
            summary.mean_activity, summary.zero_fraction,
            amplitude.m10 if amplitude else None,
            amplitude.l5 if amplitude else None,
            amplitude.relative_amplitude if amplitude else None,
            stability.interdaily_stability, stability.intradaily_variability,
            correlations[1], correlations[24],
            spectrum.dominant_period_hours, spectrum.daily_bin_power_fraction,
        )
    finally:
        stream.seek(start)
