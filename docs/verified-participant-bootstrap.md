# Verified conditional participant bootstrap

**Artificial data only.** Five-fold fixed out-of-fold predictions, 80 unique artificial participants, 40 per class, 2,000 stratified resamples per operating system. See [method](participant_bootstrap.md).

| Metric | Estimate | Lower 2.5% | Upper 97.5% |
| --- | ---: | ---: | ---: |
| roc_auc | 0.613125 | 0.490000 | 0.728781 |
| average_precision | 0.632685 | 0.534041 | 0.747381 |
| brier_score | 0.238319 | 0.218096 | 0.258403 |

These nominal 95% percentile intervals are conditional descriptive summaries. Shared training sets induce dependence among predictions; model refit, split and external-cohort uncertainty are not captured. The AUC interval includes 0.5 and the Brier interval includes 0.25 (balanced-prevalence reference). AP's interval lies above the 0.5 prevalence reference, but this is not a validated hypothesis test. No clinical conclusions follow.

## Evidence

[Locked CI run 48434153597](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48434153597), head `aed1ae7848bd223dccd0458285696ffa5ee6a13e`, Windows job 148768353600 and Ubuntu job 148768354067. Both completed 219 tests. Both original JSON outputs are preserved in [snapshot](verified-participant-bootstrap.json). Maximum absolute metric difference: 5.551115123125783e-17. No participant predictions are published.

![Conditional synthetic bootstrap intervals](assets/verified-participant-bootstrap.svg)

Regenerate the figure from the snapshot with `python -B -m examples.plot_participant_bootstrap`. Reproduce the experiment with `uv run --no-sync python -B -m examples.synthetic_participant_bootstrap`. The figure uses a common 0–1 horizontal scale and Ubuntu values, rounded only for rendering.
