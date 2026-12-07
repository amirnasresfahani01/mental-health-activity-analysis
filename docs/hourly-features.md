# Synthetic clock-hour feature extraction

The streaming implementation reuses strict minute CSV validation. It includes
only calendar dates with 1,440 unique minute observations, and computes
24 clock-hour means, 24 observed-zero fractions and an overall mean.
Complete dates are equally weighted because each contributes 60 observations
per hour. Partial and entirely absent dates are not imputed. When the
minimum complete-day threshold is unmet, coverage counts are retained but
features are unavailable.

Run the synthetic tests:

    uv run --no-sync python -B -m unittest discover -s tests -p test_hourly_features.py -v

Working state consists of fixed-size hourly accumulators; the input stream
is consumed once. No performance benchmark is claimed. Recorded clock time
is not a validated circadian phase; observed zero is not sleep or confirmed
non-wear. The strict complete-day rule excludes incomplete clock-change
dates, but device timezone and wear uncertainty remain unresolved.

This prototype has no human-data CLI. Any real-data feature extraction
requires a frozen eligibility and feature protocol, private storage,
and disclosure review. Participant-level features must not be published.
The outstanding covariate and diagnosis feasibility task remains open.
