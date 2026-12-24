# Wrist activity and depression: a participant-level analysis

[![Repository checks](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/workflows/repository-checks.yml/badge.svg)](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/workflows/repository-checks.yml) [![Locked environment restore](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/workflows/locked-restore.yml/badge.svg)](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/workflows/locked-restore.yml)

**How does everyday motor activity differ between people with depression and healthy controls?** This project compares minute-level wrist actigraphy from the public [Depresjon dataset](https://doi.org/10.5281/zenodo.1219550), giving each participant equal weight.

[Full report](docs/depresjon-aggregate-report.md) · [Interactive report](https://amirnasresfahani01.github.io/amirnasresfahani01/report-4.html) · [Figures](docs/visual-gallery.md) · [Run the code](#run-the-synthetic-prototype) · [How to cite](#citation-and-licence)

## Main result

[![55 participants. Mean activity counts per observed minute: control 210.63 (n = 32), depression 166.09 (n = 23)](docs/assets/cohort-summary.svg)](docs/depresjon-aggregate-report.md)

| Measure | Value |
| --- | --- |
| Participants | 23 in the mixed depression cohort, 32 controls |
| Included observations | 1,481,760 minutes |
| Mean difference (depression − control) | **−44.54** activity counts per minute |
| 95% participant bootstrap interval | −84.98 to −2.07 |
| Standardized difference (Hedges' g) | −0.535 |

Recorded activity was lower on average in the depression cohort. The interval is wide and its upper end is close to zero, so the size of the difference is uncertain. The comparison is unadjusted and cannot establish cause or diagnose an individual.

## Methods

1. **Verify the source.** Check the archive hash, then match each recording to one participant.
2. **Validate the recordings.** Check minute alignment, ordering, duplicates and coverage. Keep complete days of 1,440 observed minutes.
3. **Summarize each participant first.** Minutes from one person are not independent, so the participant is the unit of analysis.
4. **Estimate uncertainty.** Resample participants within cohorts 10,000 times with a fixed seed.
5. **Check the result.** A separate pandas and NumPy implementation reproduced the published estimates within 1e-10. Two alternative inclusion rules kept the same sample.

The analysis rules were recorded before the group outcomes were computed. See the [full report](docs/depresjon-aggregate-report.md) for the exact exclusions.

## Limitations

- Age, sex, medication and other cohort differences are not adjusted for.
- The depression cohort combines unipolar and bipolar participants.
- Wear time, device timezone and clock settings are unknown. Zero activity does not mean sleep.
- The sample is small and comes from a single dataset, with no external validation.

## What is real and what is synthetic

| Track | Data | What it supports |
| --- | --- | --- |
| [Group comparison](docs/depresjon-aggregate-report.md) | Human recordings | An exploratory, unadjusted difference between cohorts |
| [Classifier evaluation](docs/comprehensive-synthetic-ml-report.md) | 80 generated vectors | Testing the evaluation code: ROC AUC 0.613, permutation p = 0.07 |
| [Missingness and noise tests](docs/verified-model-robustness.md) | Generated | How the pipeline behaves when inputs degrade |
| [Dashboard](docs/dashboard.md) | Generated | Showing the full workflow, from data quality to model evaluation |
| [Feature benchmark](docs/verified-feature-scaling.md) | Generated | Up to 5.29× faster extraction with identical output |

The synthetic results say nothing about people. They test the software before it is used on human data.

## Interactive dashboard

[![Dashboard overview with cohort totals, average day and coverage heatmap](docs/assets/dashboard-overview.png)](docs/dashboard.md)

A Streamlit app walks through the pipeline on a synthetic cohort: coverage, participant features, group contrasts, robustness checks and a model benchmark with uncertainty. See the [dashboard guide](docs/dashboard.md) to run it locally or in Docker.

## Run the synthetic prototype

You need [uv](https://docs.astral.sh/uv/) (0.13.13 for the verified baseline). No human data is required.

### Initial setup

```sh
uv python install 3.12.16
uv lock --check
uv sync --locked --python 3.12.16 --no-python-downloads
uv pip check
```

### Run the example and tests

```sh
uv run --no-sync python -B -m examples.synthetic_comparison
uv run --no-sync python -B -m unittest discover -s tests -v
```

The example generates 24 recordings (60,480 minutes) with a built-in group difference of −20 units and checks that the pipeline processes them correctly. To reproduce the human-data result, follow the [data access rules](data/README.md) and the [reproduction instructions](docs/depresjon-aggregate-report.md#reproduce-the-aggregate-results).

## Next steps

Adjusted and diagnosis-specific analyses are planned, not completed. They depend on a [covariate feasibility review](docs/covariate-feasibility-protocol.md) and the [access and provenance checks](docs/NEXT_TASK.md).

## Repository guide

| Location | Contents |
| --- | --- |
| `src/` | Validation, features, group comparison, resampling and diagnostics |
| `examples/` | Runnable synthetic experiments and figure generation |
| `tests/` | Automated checks, run on Windows and Ubuntu |
| `docs/` | [Evidence index](docs/research-evidence-index.md), [engineering notes](docs/engineering-notes.md), [completion report](docs/final-engineering-report.md) and method notes |
| [`data/`](data/README.md) | Provenance and access rules only |

Raw recordings and participant-level derivatives are never committed.

## Citation and licence

Cite this repository with [CITATION.cff](CITATION.cff) and the exact commit used. Cite the dataset separately:

> Garcia-Ceja, E., Riegler, M., Jakobsen, P., Torresen, J., Nordgreen, T., Oedegaard, K. J., & Fasmer, O. B. (2018). Depresjon: A Motor Activity Database of Depression Episodes in Unipolar and Bipolar Patients. *Proceedings of the 9th ACM Multimedia Systems Conference*. https://doi.org/10.1145/3204949.3208125

The dataset is licensed CC BY-NC 4.0 with research and education conditions. The code in this repository is under the [MIT licence](LICENSE), which does not cover the dataset.

Review the code and scientific claims before research use.

**Maintainer:** [Amir Nasr Esfahani](https://github.com/amirnasresfahani01) · [Portfolio](https://amirnasresfahani01.github.io/amirnasresfahani01/) · [LinkedIn](https://www.linkedin.com/in/amirnasresfahani/)
