# Synthetic coefficient stability

The fixed logistic model is refitted in each participant-aware training fold. An explicit synthetic-only opt-in summarizes the standardized slopes by retained feature name: count, positive/negative/zero signs, mean, population standard deviation and range. Intercepts are excluded. Dropped features are not assigned zero; retained counts expose missing columns. Default evaluation omits coefficient summaries. The artificial CI example opts in.

These coefficients describe the fitted linear log-odds model conditional on the other retained features. Fold-specific scaling and imputation can differ; coefficients are per fold-specific training standard deviation, not raw-unit effects. Sign counts use exact zero, not a significance threshold. Overlapping training folds are dependent, so spread is not a confidence interval or standard error. Coefficient magnitude is not causal importance, clinical relevance or independent evidence of generalization. Public reporting is limited to artificial fixtures; opt-in is not a privacy guarantee.

Run `uv run --no-sync python -B -m unittest discover -s tests -p test_coefficient_stability.py -v`. Four tests cover arithmetic, missing columns, validation and synthetic integration. No new dependencies or human data. Review actual CI output before publishing numeric summaries.
