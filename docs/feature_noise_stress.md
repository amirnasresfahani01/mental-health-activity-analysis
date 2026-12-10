# Synthetic validation feature noise stress test

Prespecified design: 80 artificial participants, five stratified folds,
split seed 42, noise seed 2030. Fit preprocessing and logistic model once
per training fold. Add deterministic pseudo-uniform noise in [-a, a] to
observed, retained validation features after training-only standardization.
Amplitudes a = 0, 0.25, 0.5, 1, 2 are in training-standardized units,
not percentages or Gaussian standard deviations. Existing imputed cells
are left unchanged. Shared hash draws across amplitudes permit paired
comparisons; 20 repeats per nonzero amplitude, one baseline evaluation.

Report mean pooled ROC AUC, AP and Brier. No tuning on results. Perturbations
are abstract numerical stressors, not physically realistic actigraphy
measurement errors; no clipping or claims about raw feature validity.
Only two features are populated. Repeated evaluations share participants
and fitted models; they are not independent samples or confidence intervals.
No human data or clinical claims.

Run: `uv run --no-sync python -B -m examples.synthetic_feature_noise`.
Results pending CI evidence.
