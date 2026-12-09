# Synthetic ROC and precision-recall curves

The ranking utility groups tied probabilities and records cumulative false-positive and true-positive counts in descending score order, starting at (0, 0). ROC coordinates are FP/N and TP/P. Precision-recall coordinates are TP/P and TP/(TP+FP), with the initial plotting convention precision=1 at recall=0. ROC area uses trapezoids; AP uses recall increments times precision at the end of each increment, not trapezoidal PR area.

The cross-validation evaluator defaults to no curve output. The fixed artificial example explicitly opts in, so the existing locked CI prints synthetic count coordinates alongside previous aggregate metrics. No thresholds, IDs or individual probabilities are emitted. Fine-grained curve steps can reveal label patterns, so do not publish curves from human data without separate privacy review. Opt-in is a caller responsibility, not proof of data provenance.

Run `uv run --no-sync python -B -m unittest discover -s tests -p test_ranking_curves.py -v`. Five tests verify endpoints, ties, known rankings, area consistency, invalid inputs and synthetic integration. No clinical claim, new dependency or protocol change. Actual curve evidence must be reviewed before plotting.
