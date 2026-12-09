# Synthetic hourly spectral features

The prototype uses the earliest longest contiguous complete-day run (default at least three days), aggregates hourly totals, rescales and subtracts the overall mean. Hourly totals differ from means by a common factor, which cancels in normalized power. The real FFT uses a rectangular window without zero padding or interpolation.

One-sided power is squared FFT magnitude, doubled for positive frequencies except Nyquist. DC is excluded. The dominant period is the number of hourly samples divided by the index of the largest non-DC bin (first maximum on a tie). The daily-bin power fraction is power at exactly 1/24 cycles/hour divided by total non-DC power. It is not a broad circadian-band estimate. Frequency resolution is 1/N cycles/hour, so estimates are restricted to discrete bins. Leakage, harmonics and finite coverage can affect estimates. Constant or insufficient recordings yield undefined metrics.

Synthetic fixtures check a rounded 24-hour sinusoid, a two-hour alternating pattern at Nyquist, and a mixture with known relative power. These are engineering checks, not clinical or sleep findings.

Run: `uv run --no-sync python -B -m unittest discover -s tests -p test_activity_spectrum.py -v`. The lightweight standard-library workflow skips NumPy-dependent tests; the locked environment must execute them.

No human recordings were used. The existing outcome-blind covariate feasibility task is unchanged. Review and freeze a human-data feature protocol before applying this prototype to participant recordings.
