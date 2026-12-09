# Verified synthetic split sensitivity

[Source CI run](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48417997936) and [full JSON snapshot](verified-seed-sensitivity.json). All 209 tests passed on both runners. Maximum absolute difference across reported numeric values: 5.551e-17.

| Seed | Accuracy | ROC AUC | AP | Brier |
| --- | ---: | ---: | ---: | ---: |
| 42 | 0.5750 | 0.6131 | 0.6327 | 0.2383 |
| 43 | 0.5625 | 0.5816 | 0.6270 | 0.2456 |
| 44 | 0.5625 | 0.6062 | 0.6126 | 0.2396 |
| 45 | 0.5500 | 0.6066 | 0.6355 | 0.2390 |
| 46 | 0.5625 | 0.6250 | 0.6510 | 0.2358 |
| 47 | 0.5500 | 0.6344 | 0.6687 | 0.2350 |
| 48 | 0.5625 | 0.6109 | 0.6527 | 0.2378 |
| 49 | 0.5750 | 0.6256 | 0.6337 | 0.2366 |
| 50 | 0.5750 | 0.6409 | 0.6576 | 0.2341 |
| 51 | 0.5500 | 0.5841 | 0.5872 | 0.2445 |

| Metric | Mean | Population SD | Min | Max |
| --- | ---: | ---: | ---: | ---: |
| accuracy | 0.5625 | 0.0097 | 0.5500 | 0.5750 |
| roc_auc | 0.6128 | 0.0186 | 0.5816 | 0.6409 |
| average_precision | 0.6359 | 0.0225 | 0.5872 | 0.6687 |
| brier_score | 0.2386 | 0.0036 | 0.2341 | 0.2456 |
| majority_accuracy | 0.5000 | 0.0000 | 0.5000 | 0.5000 |
| prevalence_brier | 0.2500 | 0.0000 | 0.2500 | 0.2500 |

All ten runs outperform the corresponding fixed reference on these four metrics, but discrimination is modest. The same 80 fabricated participants recur across splits. The 50 model fits are not independent experiments; the spread is descriptive, not sampling uncertainty. No seed selection, human data, clinical inference or external validation.

![Split sensitivity](assets/verified-seed-sensitivity.svg)

Reproduce the experiment with `uv run --no-sync python -B -m examples.synthetic_seed_sensitivity`. Regenerate the figure from the fixed snapshot with `python -B -m examples.generate_seed_report`.
