# Verified synthetic model robustness

**Artificial data only.** Both stress experiments use 80 artificial participants, two populated features, five fixed training-fold models, split seed 42, and 20 repetitions per nonzero stress level. No model selection was performed. See [missingness method](missingness_stress.md) and [noise method](feature_noise_stress.md).

## Missingness

| Target fraction | Mean masked cells (of 148) | ROC AUC | AP | Brier |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 0.613125 | 0.632685 | 0.238319 |
| 0.1 | 15.05 | 0.603422 | 0.627765 | 0.239261 |
| 0.25 | 37.25 | 0.577578 | 0.610366 | 0.242072 |
| 0.5 | 73.75 | 0.540422 | 0.571748 | 0.245477 |
| 1 | 148 | 0.500000 | 0.500000 | 0.250129 |

## Standardized feature noise

| Amplitude | ROC AUC | AP | Brier |
| ---: | ---: | ---: | ---: |
| 0 | 0.613125 | 0.632685 | 0.238319 |
| 0.25 | 0.612875 | 0.627414 | 0.238839 |
| 0.5 | 0.610875 | 0.621230 | 0.239744 |
| 1 | 0.602437 | 0.605267 | 0.242668 |
| 2 | 0.576844 | 0.580715 | 0.252491 |

![Synthetic robustness profiles](assets/verified-model-robustness.svg)

Both stressors degrade mean discrimination and probability error on this fixture. At complete masking, AUC and AP reach 0.5. At noise amplitude 2, Brier exceeds the balanced-prevalence reference 0.25. Stress scales are not directly comparable. Repeated perturbations share participants and trained models; means are descriptive, not confidence intervals. Noise is an abstract standardized numerical perturbation, not calibrated device error. Missingness is validation-only, not raw recording gaps or informative missingness. No human-data or clinical inference is warranted.

## Evidence and reproduction

- Missingness: [CI run 48443615127](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48443615127), head `ae34b136fe9e1c3b350c3bbc205a40d537718bd3`, Ubuntu job 148801423456, Windows job 148801423889; 223 tests passed per OS.
- Noise: [CI run 48447022510](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48447022510), head `6d4a676c8fb9952c8d4c81f142c218922d7a8eec`, Ubuntu job 148813239801, Windows job 148813239361; 226 tests passed per OS.
- Both original parsed outputs are preserved in [snapshot](verified-model-robustness.json). Maximum absolute row-field difference: 2.7755575615628914e-17.

```sh
uv run --no-sync python -B -m examples.synthetic_missingness_stress
uv run --no-sync python -B -m examples.synthetic_feature_noise
python -B -m examples.plot_model_robustness
```

The SVG uses Ubuntu values, linear horizontal stress scales and common vertical scales within each metric group. No participant-level outputs are published.
