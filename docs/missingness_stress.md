# Synthetic validation missingness stress test

Prespecified artificial fixture: 80 participants, five stratified folds,
split seed 42, mask seed 2029. Fit preprocessing and fixed logistic model
once per training fold, with no change to training features. Mask only
observed, training-retained validation feature cells with nominal rates
0%, 10%, 25%, 50%, 100%. Existing missing values remain missing.
Use deterministic hash-based pseudo-uniform draws keyed by participant,
feature and repetition, independent of labels as inputs; masks are nested
across rates within each repetition. Report actual mean number of masked
cells and eligible cell count. The zero-mask baseline runs once; each
other rate runs 20 times, including the identical complete-mask endpoint.

Report mean pooled ROC AUC, AP and Brier across repetitions. No selection
of best masks or model settings. The 100% endpoint uses training median
imputation; fold-specific fitted parameters can yield different scores.
Do not assume its pooled AUC is exactly 0.5. This evaluates inference-time
feature loss, not raw recording gaps, training-time missingness, informative
missingness, or independent external validation. Repeated masks share the
same participants and are not independent samples or confidence intervals.
Only two activity features are populated in this artificial fixture.
No clinical interpretation is warranted.

Run: `uv run --no-sync python -B -m examples.synthetic_missingness_stress`.
Numerical results pending CI evidence.
