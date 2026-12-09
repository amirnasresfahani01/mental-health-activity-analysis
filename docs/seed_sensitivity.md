# Synthetic split sensitivity

The fixed overlapping 80-vector fixture is evaluated using five participant-aware folds for each of ten prespecified seeds, 42 through 51 inclusive. Each run independently refits training-only preprocessing and the same fixed regularized logistic model. Report all ten pooled accuracy, ROC AUC, average precision and Brier results, plus majority accuracy and prevalence Brier references. Summaries use the mean, population standard deviation and observed minimum and maximum across runs. No best seed is selected and no tuning is performed.

This is 50 training fits on the same artificial participants, not 800 independent participants or 50 independent experiments. Spread describes sensitivity to partition assignments, not sampling uncertainty, confidence intervals, or external generalization. No human data or clinical claims. The existing outcome-blind covariate task is unchanged.

Run `uv run --no-sync python -B -m examples.synthetic_seed_sensitivity`. Four tests cover invalid seed lists, complete reporting, deterministic order independence, independent pipeline calls and summary arithmetic. The existing locked CI jobs emit aggregate JSON; review actual logs before publishing results.
