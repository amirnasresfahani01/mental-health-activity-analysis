# Model card: synthetic activity-pattern benchmark

**Intended use:** demonstrate leakage-safe evaluation and uncertainty reporting. **Out of scope:** diagnosis, screening, treatment, clinical efficacy and causal inference.

**Data:** 120 artificial IDs with balanced labels and four Gaussian features. See the [data card](dashboard-data-card.md).

**Models:** logistic regression and a random forest (100 trees, depth 4) with fixed settings and no tuning. Five stratified folds, seed 42. Median imputation and scaling are fitted on the training folds. Each ID gets one out-of-fold prediction.

## Results

Estimate and 95% interval:

| Model | ROC AUC | Average precision | Brier score (lower is better) |
| --- | --- | --- | --- |
| Logistic regression | 0.744 [0.647, 0.824] | 0.772 [0.685, 0.847] | 0.206 [0.172, 0.246] |
| Random forest | 0.676 [0.576, 0.765] | 0.647 [0.554, 0.763] | 0.236 [0.200, 0.277] |

The [evidence file](verified-dashboard-benchmark.json) holds the unrounded values, and a test checks this table against it.

## How to read them

- The intervals use 1,000 stratified resamples of fixed predictions. They leave out the uncertainty from retraining and from new data.
- The intervals overlap and no formal comparison was made, so neither model is claimed to be better.
- Metrics pool predictions from five separately fitted models, which can differ slightly from averaging the metric per fold.
- Permutation importance describes these fitted models. It is not causal.
- There is no external validation, calibration assessment or fairness assessment.
