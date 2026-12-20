# Model card — artificial activity-pattern benchmark

Intended use: demonstrate evaluation methodology and engineering skills. Prohibited interpretation: diagnosis, screening, treatment, clinical efficacy or causal inference.

Data: 120 unique artificial IDs, balanced binary labels, four Gaussian features with injected class shifts and approximately 8% missingness probability. Independent of wearable feature extraction.

Models: logistic regression and random forest (100 trees, depth 4), fixed settings, five stratified folds, seed 42. Median imputation and scaling fitted on training folds. One out-of-fold probability per ID. Held-out permutation importance is descriptive, not causal.

| Model | AUC | 95% bootstrap interval | AP | Brier |
|---|---:|---:|---:|---:|
| Logistic regression | .744 | .647–.824 | .772 | .206 |
| Random forest | .676 | .576–.765 | .647 | .236 |

Intervals use 1,000 stratified resamples of fixed predictions, not retraining. No external validation, demographic fairness assessment, calibration validation or formal model superiority claim. Artificial labels and shifts limit generalization. See phase 5 and 6 evidence.
