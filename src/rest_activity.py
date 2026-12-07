"""Descriptive amplitude features of a synthetic 24-hour activity profile."""
from dataclasses import dataclass
from math import isfinite
from numbers import Real
from statistics import mean


@dataclass(frozen=True, slots=True)
class RestActivityAmplitude:
    m10: float
    l5: float
    m10_start_hour: int
    l5_start_hour: int
    relative_amplitude: float | None


def summarize_amplitude(hourly_mean) -> RestActivityAmplitude:
    """Find circular clock-hour windows on the mean 24-hour profile.

    M10 is the largest mean of ten consecutive hourly values, L5 the
    smallest mean of five. Ties use the earliest recorded start hour.
    Windows may cross midnight. This is not a physiological phase estimate.
    """
    values = tuple(hourly_mean)
    if len(values) != 24 or any(
        isinstance(v, bool) or not isinstance(v, Real)
        or not isfinite(v) or v < 0 for v in values
    ):
        raise ValueError("Expected 24 finite nonnegative hourly means")
    extended = values + values
    m10_windows = [mean(extended[h:h+10]) for h in range(24)]
    l5_windows = [mean(extended[h:h+5]) for h in range(24)]
    m10_start = max(range(24), key=m10_windows.__getitem__)
    l5_start = min(range(24), key=l5_windows.__getitem__)
    m10, l5 = float(m10_windows[m10_start]), float(l5_windows[l5_start])
    # Rescale before forming the denominator to avoid overflow.
    amplitude = ((1 - l5 / m10) / (1 + l5 / m10)) if m10 else None
    return RestActivityAmplitude(m10, l5, m10_start, l5_start, amplitude)
