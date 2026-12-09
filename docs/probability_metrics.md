# Synthetic probability evaluation

The existing five-fold evaluator now returns aggregate out-of-fold ROC AUC, noninterpolated average precision (AP, not trapezoidal PR-AUC), Brier score and five equal-width reliability bins. Tied scores receive half credit for ROC AUC and are grouped before AP updates. Empty bins have undefined means; probability one is included in the final bin. Compare against probabilities equal to each fold's training prevalence, not hard majority labels. Both classes are required. No individual scores are returned.

The artificial 80-vector fixture intentionally overlaps classes and has missing mean-activity values. These are fabricated feature vectors, not minute recordings or clinical evidence. The fixed model is refitted per fold; no tuning or calibration fitting is performed. Pooled scores from different folds may have different scales. Reliability bins are descriptive, not proof of calibration, especially with few observations. No uncertainty or external validation is claimed.

Run `uv run --no-sync python -B -m examples.synthetic_probability_evaluation` to print aggregate JSON. Seven additional tests check known rankings, ties, boundary cases, stable sigmoid and overlapping fixture integration.

## Reproducible CI evidence

The locked environment workflow runs the example on both supported operating systems and emits aggregate JSON in the named evaluation step. The workflow records the checkout revision and runtime through GitHub Actions and the preceding runtime checks. Only the fixed artificial fixture is evaluated; no external data, identifiers or individual scores are emitted. Review the actual job output before publishing numeric results. Compare metrics across runners with floating-point tolerances, not exact byte equality. No extra runner or dependency is required.
