# Grouped full-refit bootstrap sensitivity (synthetic only)

Prespecified experiment: 80 artificial participants, 40 per class,
200 attempted stratified participant resamples, split seed 42, bootstrap
seed 2031, five folds. Sample original IDs with replacement within class.
Recompute stratified folds on unique sampled IDs, then expand multiplicities
inside each fold. All copies of an original participant stay on one side
of each split. Fit imputation, scaling and fixed logistic regression on
expanded training copies only. Pool validation predictions with their
sampled multiplicities. Report nominal 2.5th and 97.5th percentile
endpoints for AUC, AP and Brier and original unresampled CV estimates.

Draws with fewer than five distinct IDs in either class are counted and
skipped without replacement retries. Other failures stop execution.
Report attempted and completed counts; endpoints condition on feasible
draws. This includes training/refit variation unlike the fixed OOF
bootstrap, but resampled cohorts overlap, class proportions are fixed,
and fold training sizes and distinct counts vary. The percentile spread
is not a coverage-validated confidence interval for future performance.
No independent external test, clinical inference, or causal interpretation.

Run: `uv run --no-sync python -B -m examples.synthetic_refit_bootstrap`.
Only aggregate artificial results are returned. Results pending CI.
