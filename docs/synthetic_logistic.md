# Synthetic logistic baseline

The prototype uses one feature vector per artificial participant, deterministic stratified 75/25 holdout, training-only imputation and scaling, and fixed L2-regularized logistic regression (penalty 0.1 on mean loss, unpenalized intercept). Newton optimization with backtracking rejects nonconvergence. The classification threshold is 0.5. Majority class is determined on training labels only, with ties assigned to class 0. No hyperparameter search is performed.

The deliberately separable 40-participant fixture checks the engineering pipeline, not clinical discrimination. Expected holdout size is 10, with five members per class. Metrics are accuracy, precision, recall, F1 and confusion counts; undefined ratios are None. The fixture's expected perfect classification is not evidence about depression. No human recordings, real labels or participant derivatives are used.

Run `uv run --no-sync python -B -m unittest discover -s tests -p test_synthetic_logistic.py -v`. Seven tests cover metric arithmetic, undefined ratios, optimizer behavior, holdout evaluation and duplicate rejection. NumPy is already locked; no dependency changes. Real-data protocol, validation strategy, uncertainty, calibration and external validation remain unresolved. The outcome-blind covariate task is unchanged.
