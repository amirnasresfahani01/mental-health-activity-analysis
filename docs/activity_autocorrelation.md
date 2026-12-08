# Synthetic hourly autocorrelation

This engineering prototype reuses the longest contiguous complete-day rule (earliest tie). Hourly totals are proportional to hourly means. For lag k in hours, the ACF is the sum of centered products at separation k divided by the full centered sum of squares. A single global mean is used; this is not pairwise Pearson correlation. Constant profiles, insufficient coverage (default two complete contiguous days), and lags at least as long as the series yield undefined values. No missing day is bridged.

For 48 alternating synthetic hourly values, the expected lag-1 ACF is -47/48 and the lag-24 ACF is 24/48. These are mathematical fixtures, not observed human results.

Run `uv run --no-sync python -B -m unittest discover -s tests -p test_activity_autocorrelation.py -v` from the repository root in the restored environment. The expected result is five passing test methods; check actual CI before claiming success.

The covariate feasibility task remains unchanged. Do not apply this feature to human recordings or publish participant derivatives without a reviewed analysis protocol and approved local handling.
