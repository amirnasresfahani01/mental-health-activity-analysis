# Verified synthetic label permutation test

**Artificial data only.** The prespecified 199-label permutation experiment refitted 1,000 models per operating system, with five stratified folds and training-only preprocessing. See [method](label_permutation.md).

| Metric | Value |
| --- | ---: |
| Observed ROC AUC | 0.613125 |
| Null mean AUC | 0.4814839824120603 |
| Null minimum | 0.2640625 |
| Null maximum | 0.6975 |
| Null values at least observed | 13 / 199 |
| Monte Carlo p-value | 0.07 |

The upper-tail result does not cross the conventional 0.05 reference threshold. This does not establish absence of association, clinical performance or human-data validity. The null distribution is not a confidence interval. Exchangeability is an assumption; do not generalize to clustered or confounded labels. No post-result tuning was performed.

## Evidence and reproduction

[Locked CI run 48421963009](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48421963009), PR head `848b9eeefd1d2e361d115a120a735a7d53731661`, Windows job 148725330725 and Ubuntu job 148725331134. Both ran 214 tests successfully and emitted identical parsed experiment JSON. The [snapshot](verified-label-permutation.json) is copied from those logs. Reproduce using the locked environment:

```sh
uv run --no-sync python -B -m examples.synthetic_label_permutation
uv run --no-sync python -B -m examples.plot_label_permutation
```

![Synthetic null distribution](assets/verified-label-permutation.svg)

The histogram uses fixed width 0.1 bins on [0,1], with the final bin including 1. The vertical line marks the observed statistic, not a significance threshold.
