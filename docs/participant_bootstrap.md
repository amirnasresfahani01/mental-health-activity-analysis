# Conditional participant-level bootstrap (synthetic only)

Prespecified configuration: 80 fabricated participants, five stratified
folds, split seed 42, bootstrap seed 2028, 2,000 resamples. Obtain one
out-of-fold probability per unique participant with training-only
imputation, scaling and fixed logistic fitting. Keep predictions fixed.
Sample participant label/probability pairs with replacement independently
within each label stratum, maintaining 40 per class. Compute pooled ROC AUC,
average precision and Brier score for each draw. Report original estimates
and nominal 95% percentile intervals using linear interpolation at
indices (B-1)*0.025 and (B-1)*0.975 in sorted draws.

These are conditional descriptive intervals, not validated confidence
intervals for a model training procedure or clinical population. Shared
training sets induce dependence among OOF predictions. Stratification fixes
class prevalence, which affects AP and Brier interpretation. No refits
occur during bootstrap; training, split and external-cohort uncertainty
are not captured. Do not resample folds or interpret draws as independent
participants. A separate refit-based experiment would need grouped copies
of each original participant and an appropriate evaluation design.

Run in the existing locked environment:
```sh
uv run --no-sync python -B -m examples.synthetic_participant_bootstrap
```

Only aggregate synthetic summaries are returned. No human input is intended.
Numerical results remain pending verified execution.
