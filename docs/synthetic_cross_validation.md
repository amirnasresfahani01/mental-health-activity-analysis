# Synthetic participant-aware cross-validation

Five deterministic stratified folds by unique artificial participant ID. Each class must have at least five participants by default. Every participant appears in validation exactly once; repeated windows are assigned together by the fold allocator, but the evaluator requires one vector per participant. Preprocessing and the fixed L2 logistic model are refitted independently in each fold. Majority class is determined on fold training labels only. Pooled confusion counts and metrics combine out-of-fold predictions, not an unweighted mean of fold metrics.

The separable 40-participant engineering fixture uses 32 training and eight validation participants in each fold. Perfect discrimination is an intentional fixture property, not evidence about human depression. Five folds and seed 42 are engineering defaults. No model selection, independent external holdout, uncertainty or clinical validation is claimed. This is separate from the unchanged outcome-blind covariate task.

Run `uv run --no-sync python -B -m unittest discover -s tests -p test_synthetic_cross_validation.py -v`. Seven tests cover fold partition, unequal class sizes, invalid inputs, pooled metrics, preprocessing refit and duplicates. No new dependencies or human data.
