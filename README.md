# Mental Health & Activity Data Analysis

[Project reports PDF, page 4](https://github.com/amirnasresfahani01/amirnasresfahani01/blob/830c853755ef2872515bf064f180cc2c79707fd7/docs/project-reports.pdf) · [Interactive report](https://github.com/amirnasresfahani01/amirnasresfahani01/blob/830c853755ef2872515bf064f180cc2c79707fd7/docs/report-4.html) (download and open locally)

How does average wrist activity differ between the two Depresjon cohorts? The analysis gives each participant equal weight.

**Status: research prototype with an exploratory dataset report.** The Python pipeline validates streaming CSV records and builds participant-level summaries. Public examples and CI use synthetic recordings. See the [Depresjon aggregate report](docs/depresjon-aggregate-report.md) for the observed group comparison, sensitivity checks, and limitations.

[![Repository checks](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/workflows/repository-checks.yml/badge.svg)](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/workflows/repository-checks.yml) [![Locked environment restore](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/workflows/locked-restore.yml/badge.svg)](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/workflows/locked-restore.yml)

**Before any new human-data analysis**, review the [pending access and provenance checks](docs/NEXT_TASK.md). The published comparison is unadjusted. Adjusted and diagnosis-specific analyses remain proposals.

[Observed results](docs/depresjon-aggregate-report.md) · [Synthetic demo](#run-the-synthetic-prototype) · [Figure gallery](docs/visual-gallery.md)

[![55 participants   •   Activity counts per observed minute. Control  (32) 210.63, Depression*  (23) 166.09](docs/assets/cohort-summary.svg)](docs/depresjon-aggregate-report.md)

The mixed depression cohort averaged 44.54 fewer counts per minute. The participant bootstrap 95% interval for the difference was −84.98 to −2.07. This descriptive comparison cannot establish cause or diagnose an individual.

## Research evidence at a glance

| Track | Verified evidence | Scope |
| --- | --- | --- |
| Human-data exploration | [Depresjon aggregate report](docs/depresjon-aggregate-report.md) | Historical exploratory group comparison; no adjusted or diagnostic findings |
| Feature engineering | [Feature scaling benchmark](docs/verified-feature-scaling.md) | Artificial recordings; up to 5.29x speedup on the reported workload |
| Synthetic ML | [Integrated evidence summary](docs/comprehensive-synthetic-ml-report.md) | 80 fabricated vectors; fixed participant-aware evaluation |
| Statistical checks | [Permutation test](docs/verified-label-permutation.md) · [Conditional bootstrap](docs/verified-participant-bootstrap.md) · [Grouped full refit](docs/verified-refit-bootstrap.md) | Artificial data; descriptive uncertainty, not clinical validation |
| Robustness | [Missingness and noise](docs/verified-model-robustness.md) | Validation-only synthetic stress tests |

**Verified engineering checkpoint:** 363 tests passed per OS in [locked CI run 49431587716](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/49431587716) at PR 89 head `4f7a55adb475ed76524df0e4f30a7fb74fab41b5`. Seven historical synthetic experiments matched 13 reference snapshots per OS. Two fabricated ZIP scenarios matched across both OS. This is a historical checkpoint, not a live test counter.

### Synthetic evaluation highlights

| Metric | Value |
| --- | ---: |
| ROC AUC | 0.613125 |
| Average precision | 0.632685 |
| Brier score | 0.238319 |
| Label permutation p-value | 0.07 |

The permutation result does not cross the conventional 0.05 reference threshold. The grouped full-refit AUC percentile spread is 0.371469–0.740328; it is not a coverage-validated confidence interval. None of these synthetic metrics establishes performance on people.

[Read the complete evidence summary](docs/comprehensive-synthetic-ml-report.md) · [Explore all figures](docs/visual-gallery.md)

![Synthetic robustness profiles: missingness and standardized noise](docs/assets/verified-model-robustness.svg)

## Research question

How do daily motor activity patterns differ between individuals with depression and healthy controls?

This project investigates group-level associations using actigraphy data. It is not a clinical diagnostic tool, a causal study, or a study of first-onset depression or bipolar disorder.

## Data

The initial dataset is [Depresjon](https://datasets.simula.no/depresjon/). The [versioned Zenodo record](https://doi.org/10.5281/zenodo.1219550) publishes the archive and its checksum. See [data provenance](data/README.md) for the exact artifact and local handling requirements.

Raw participant-level data must not be committed to this public repository. Dataset acquisition and validation follow the local-only preflight documented in this repository. No attempt will be made to identify participants.

## Proposed scientific workflow

1. Verify data provenance, permissions, schema and participant identifiers.
2. Validate timestamps, sampling intervals, duplicates, missingness and recording coverage.
3. Define inclusion criteria and preprocessing rules before inspecting group differences.
4. Extract daily and hourly activity features, with explicit handling of incomplete recording periods.
5. Compare groups at the participant level; report effect sizes, uncertainty and relevant limitations.
6. Document figures, methods, assumptions and reproducibility instructions.

Repeated observations within one participant are not independent. Zero recorded activity is not automatically equivalent to sleep. Any later predictive modelling must use participant-aware splitting and training-only preprocessing.

## Engineering architecture

```text
Source files
    -> schema and quality validation
    -> reproducible preprocessing
    -> partitioned analytical storage
    -> feature extraction
    -> statistical analysis
    -> reviewed figures and reports
```

The initial implementation uses Python's standard library for a small, testable streaming baseline. The source-to-comparison path is runnable on synthetic recordings; partitioned storage and real-data feature extraction remain planned. Efficient columnar storage (Parquet) and SQL-based or lazy processing (e.g. DuckDB or Polars) will be evaluated as needed. Distributed processing with Apache Spark is an optional extension, justified by measured workload requirements rather than record count alone.

## Scalability and benchmarking

Scientific analysis and engineering benchmarks are separate activities.

| Target workload | Status |
| --- | --- |
| Original Depresjon dataset | Exploratory aggregate report available; full reusable real-data pipeline remains planned |
| 1 million records | Synthetic integer stream and CSV benchmark measured |
| 10 million records | Synthetic integer stream benchmark measured |
| 100 million records | Proposed stretch target, subject to available resources |

Benchmarks may use explicitly labelled synthetic data or suitable licensed real datasets. Synthetic observations are not evidence about human mental health.

Benchmark reports will record dataset size and schema, environment and hardware, code revision, elapsed time, throughput, peak memory, storage usage, correctness checks and applicable compute cost. No performance target is claimed as achieved before measurement. See [reviewed synthetic benchmark summary](docs/benchmarks.md) for historical measurements, source fingerprints and limitations. CSV performance must be remeasured after parser refactoring.

## Reproducibility and repository layout

Current implementation: `src/`, `tests/`, `examples/`, `benchmarks/`, `data/` and `docs/`. Other directories below are planned; no human data or private outputs belong in Git.

```text
src/            Reusable data processing and analysis code
notebooks/      Exploratory analysis and documented examples
data/           Data provenance and access instructions only
tests/          Automated correctness checks
configs/        Versioned non-secret configuration
benchmarks/     Benchmark code and reviewed reports
docs/           Research protocol and technical documentation
results/        Reviewed, non-sensitive outputs
```

The current environment is locked to CPython 3.12.16 and tested with uv 0.13.13. The dependency manifest and `uv.lock` are versioned; initial fresh, cache-free installations and synthetic smoke tests passed on GitHub-hosted Windows 2025 and Ubuntu 24.04 at PR head `3163302` ([restore run](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/47710054207)). Lockfile bytes matched the committed blob on both systems. The latest Codex Cloud configuration restoration remains unverified. The streaming baseline uses the standard library; independent reproduction and the synthetic regression prototypes use the locked NumPy and pandas environment.

### Initial setup

From a clean checkout, using the official uv distribution (0.13.13 for the verified baseline):

```sh
uv python install 3.12.16
uv lock --check
uv sync --locked --python 3.12.16 --no-python-downloads
uv pip check
uv run --no-sync python -B -m unittest discover -s tests -v
```

For an existing environment, inspect it first and preserve any local work. Do not regenerate the lockfile or replace the system Python. These commands are infrastructure checks, not scientific analyses. See [data provenance](data/README.md) before obtaining the dataset.

### Run the synthetic prototype

From the repository root, after restoring the environment:

```sh
uv run --no-sync python -B -m unittest discover -s tests -v
uv run --no-sync python -B -m examples.synthetic_comparison
uv run --no-sync python -B -m examples.synthetic_coverage
```

The example generates 24 synthetic recordings (60,480 minute observations), validates the provisional CSV schema and compares 12 synthetic participants per group. The deliberately constructed mean difference is -20 activity units. These are engineering checks, not findings about depression. The test suite includes synthetic analysis and archive safety fixtures in addition to repository ignore-rule tests. Check the Actions status for the current revision rather than assuming it passed.

### Visual results

[Explore the visual research gallery](docs/visual-gallery.md), including the published aggregate contrast and clearly labelled synthetic activity-feature examples.

![Synthetic activity feature comparison](docs/assets/synthetic-activity-profiles.svg)

### Technical documentation

- [Activity summary](docs/activity_summary.md)
- [CSV validation](docs/activity_csv.md)
- [Local-only archive preflight](docs/data_preflight.md)
- [Participant-level aggregation](docs/participant_summary.md)
- [Draft recording and analysis contract](docs/analysis_contract.md)
- [Depresjon aggregate report](docs/depresjon-aggregate-report.md)
- [Exploratory group comparison](docs/group_comparison.md)
- [Synthetic performance measurements](docs/benchmarks.md)
- [Hourly autocorrelation](docs/activity_autocorrelation.md)
- [Spectral features](docs/activity_spectrum.md)
- [Integrated synthetic feature extraction](docs/integrated_features.md)
- [Single-pass feature extraction](docs/single_pass_features.md)
- [Verified feature benchmark](docs/verified-feature-benchmark.md): 4.66–5.22x speedup on a synthetic 43,200-row workload with exact output parity.
- [Verified feature scaling](docs/verified-feature-scaling.md): 259,200 synthetic rows, 5.29x speedup with exact parity on one Ubuntu runner.
- [Verified synthetic ML evaluation](docs/verified-synthetic-ml.md): overlapping artificial vectors, modest discrimination and documented errors.
- [Integrated synthetic ML evidence](docs/comprehensive-synthetic-ml-report.md)
- [Research evidence navigation](docs/research-evidence-index.md)
- [Research readiness report](docs/research-readiness-report.md): verified engineering checkpoint and pending local scientific gates.
- [Integrated synthetic statistical review](docs/synthetic-statistical-review.md): diagnosis screening, exact contrast, deletion sensitivity and multiplicity.
- [Engineering release candidate](docs/engineering-release-candidate.md): scope, verified baseline and outstanding gates.
- [Dependency security audit](docs/dependency-security.md): exact locked PyPI versions checked against OSV.
- [Engineering completion report](docs/final-engineering-report.md): verified release-candidate evidence and outstanding gates.
- [Scientific readiness checkpoint](docs/scientific-readiness-checkpoint.md): completed planning and pending local gates.
- [Local execution readiness](docs/local-execution-readiness.md): verified fabricated scenarios; local gates pending.
- [Archive pipeline readiness](docs/archive-pipeline-readiness.md): verified end-to-end fabricated ZIP and local scientific handoff.
- [Next task](docs/NEXT_TASK.md)

## Privacy and research integrity

- Keep credentials, raw human data and sensitive research artifacts out of Git history.
- Review notebooks, logs and outputs before publication; ignore rules alone do not guarantee privacy.
- Report actual results, including unsuccessful experiments and limitations.
- Clearly distinguish planned work from verified findings and engineering tests.
- The prototype implementation, tests and technical documentation were produced with AI assistance under maintainer direction. Automated validation does not establish independent programming proficiency. Review code and scientific claims before research use.

## Licence and citation

A software licence has not yet been selected. Dataset usage terms are separate from any future software licence. Repository citation metadata is provided in [CITATION.cff](CITATION.cff). Cite the exact software revision used. For the source dataset and original dataset paper, see [data provenance](data/README.md) and the [aggregate report](docs/depresjon-aggregate-report.md).

## Maintainer

Amir Nasr Esfahani — independent research-oriented learning project.
