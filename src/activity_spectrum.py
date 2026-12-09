"""Frequency-domain features for synthetic hourly activity recordings."""
from dataclasses import dataclass
from typing import TextIO

from src.activity_stability import longest_complete_run


@dataclass(frozen=True, slots=True)
class ActivitySpectrum:
    observed_days: int
    complete_days: int
    contiguous_complete_days: int
    dominant_period_hours: float | None
    daily_bin_power_fraction: float | None


def extract_spectrum(stream: TextIO, *, minimum_days: int = 3) -> ActivitySpectrum:
    """Rectangular-window, mean-centered, one-sided FFT power.

    No interpolation, padding or gap bridging. The daily bin is exactly
    1/24 cycles/hour for complete calendar days. Undefined metrics are None.
    Synthetic prototype only; not a frozen human-data protocol.
    """
    if type(minimum_days) is not int or minimum_days < 2:
        raise ValueError("minimum_days must be an integer of at least two")
    observed, complete, run = longest_complete_run(stream)
    return spectrum_from_run(observed, complete, run, minimum_days=minimum_days)


def spectrum_from_run(observed, complete, run, *, minimum_days):
    """Compute features from an internally validated contiguous hourly run."""
    import numpy as np

    days = len(run)
    empty = ActivitySpectrum(observed, complete, days, None, None)
    if days < minimum_days:
        return empty
    scale = max(max(row) for row in run)
    if not scale:
        return empty
    values = np.asarray([v / scale for row in run for v in row], dtype=float)
    if np.all(values == values[0]):
        return empty
    centered = values - values.mean()
    # Double positive-frequency bins except the Nyquist endpoint.
    power = np.abs(np.fft.rfft(centered)) ** 2
    power[0] = 0.0
    power[1:-1] *= 2.0
    total = float(power.sum())
    if not total:
        return empty
    peak = int(np.argmax(power[1:])) + 1
    return ActivitySpectrum(observed, complete, days, len(values) / peak,
                            float(power[days] / total))
