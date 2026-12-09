# Integrated synthetic feature extraction

The feature vector combines four coverage fields and eleven descriptive, rhythm, autocorrelation and spectral metrics. It contains neither participant identifiers nor cohort labels. Missing or undefined metrics remain None; there is no imputation.

| Feature family | Coverage requirement |
| --- | --- |
| Mean, zero fraction, M10, L5, relative amplitude | All complete days, minimum one |
| IS, IV, ACF at 1 and 24 hours | Earliest longest contiguous complete run, minimum two days |
| Dominant period and daily-bin power fraction | Same contiguous run, minimum three days |

These distinct coverage rules are intentional and are not interchangeable. Zero recorded activity is not a sleep measure. The FFT daily fraction refers to exactly one frequency bin.

The adapter reuses five existing extraction passes over a stable, seekable text stream. It validates coverage agreement and restores the original position, including on failure. It does not claim single-pass efficiency or protection from concurrent changes to the input; use an immutable recording during extraction. A future optimized implementation needs equivalence tests and measured benchmarks.

Run `uv run --no-sync python -B -m unittest discover -s tests -p test_integrated_features.py -v` in the locked environment. Six synthetic tests cover known values, gaps, incomplete days, thresholds and stream behavior. No human-data feature vectors may be published. This does not freeze a human-data protocol or resolve the outstanding covariate feasibility task.
