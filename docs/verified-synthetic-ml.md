# Verified overlapping synthetic classification

Both locked CI jobs on 9 December 2026 emitted identical parsed aggregate results. [Source run](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48381341191); [JSON snapshot](verified-synthetic-ml.json). All 187 tests passed on both runners.

| Metric | Logistic | Reference |
| --- | ---: | ---: |
| Accuracy | 0.5750 | 0.5000 |
| Precision | 0.5938 | undefined |
| Recall | 0.4750 | 0 |
| F1 | 0.5278 | 0 |
| ROC AUC | 0.6131 | 0.5000 |
| Average precision | 0.6327 | 0.5000 |
| Brier score | 0.2383 | 0.2500 |

The reference is the training majority for hard labels and training prevalence for probabilities. Confusion counts: TN 27, FP 13, FN 21, TP 19. Fold accuracies: 62.50%, 43.75%, 75.00%, 43.75%, 62.50%. Two folds underperform the majority baseline. This is modest discrimination on a deliberately fabricated overlapping 80-vector fixture, not evidence about human depression. Five folds, fixed seed 42, no tuning, two retained feature columns, no external validation or uncertainty estimate. Calibration bins are descriptive only. Full ROC and precision-recall curves cannot be reconstructed from these aggregate results alone.

![Verified synthetic evaluation dashboard](assets/verified-synthetic-ml.svg)

Reproduce with `uv run --no-sync python -B -m examples.synthetic_probability_evaluation`. See [method](probability_metrics.md).
