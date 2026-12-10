# Synthetic machine learning evaluation — evidence summary

## Scope and design

This is an engineering and statistical demonstration on 80 fabricated feature vectors (40 per class), not a depression classifier validated on people. Only two activity features are populated. Five stratified participant folds, fixed split seed 42, training-only median imputation and standardization, fixed L2 logistic regression (penalty 0.1). No hyperparameter search, independent test cohort or clinical decision threshold was established.

## Baseline and statistical checks

| Metric | Verified value |
| --- | ---: |
| Accuracy | 0.575 |
| ROC AUC | 0.613125 |
| Average precision | 0.6326850965754818 |
| Brier score | 0.23831902144351602 |
| Balanced prevalence Brier reference | 0.25 |
| Label permutation upper-tail p-value | 0.07 |

The [baseline report](verified-synthetic-ml.md) provides the original evidence. [Ten-seed sensitivity](verified-seed-sensitivity.md) describes split variability; [199 label permutations](verified-label-permutation.md) do not cross the conventional 0.05 reference threshold. These results do not demonstrate absence of association or clinical utility.

![Synthetic permutation null](assets/verified-label-permutation.svg)

## Uncertainty

[Conditional bootstrap](verified-participant-bootstrap.md): 2,000 fixed OOF prediction resamples; AUC spread 0.490000–0.728781. [Grouped full-refit bootstrap](verified-refit-bootstrap.md): 200 completed draws, AUC spread 0.371469–0.740328. All copies of each resampled original ID remain together within a fold split. Neither spread is coverage-validated, and neither replaces external testing.

![Conditional bootstrap intervals](assets/verified-participant-bootstrap.svg)

## Robustness

[Verified robustness report](verified-model-robustness.md) compares validation-only feature loss and bounded standardized noise. AUC falls to 0.5 under complete masking and 0.576844 at noise amplitude 2. Brier reaches 0.250129 and 0.252491, respectively. These are descriptive artificial stress tests, not real recording or device-error models.

![Synthetic robustness profiles](assets/verified-model-robustness.svg)

## Limitations and next gates

- Artificial labels, two populated features, fixed class prevalence and small fixture.
- Overlapping fold training sets and resampled cohorts induce dependence.
- No claims of diagnosis, causal association, real-world performance or generalizability.
- Human-data analysis requires a separately approved local protocol, outcome-blind covariate and diagnosis feasibility checks, privacy review, and independently reviewed design. Do not upload human recordings or participant-level derivatives.
- Aggregate evidence comes from the linked locked Windows and Ubuntu CI runs; reproducible calculations do not establish clinical validity.

## Reproduction

Restore the repository's exact locked environment and run:

```sh
uv sync --locked
uv run --no-sync python -B -m unittest discover -s tests -v
uv run --no-sync python -B -m examples.synthetic_probability_evaluation
uv run --no-sync python -B -m examples.synthetic_seed_sensitivity
uv run --no-sync python -B -m examples.synthetic_label_permutation
uv run --no-sync python -B -m examples.synthetic_participant_bootstrap
uv run --no-sync python -B -m examples.synthetic_missingness_stress
uv run --no-sync python -B -m examples.synthetic_feature_noise
uv run --no-sync python -B -m examples.synthetic_refit_bootstrap
```

See the [visual gallery](visual-gallery.md) and individual reports for source run IDs and limitations. This is a technical evidence summary, not a manuscript or clinical validation report.
