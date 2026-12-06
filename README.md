# Mental Health & Activity Data Analysis

A research-oriented project on physical activity and mental health, designed for reproducible scientific analysis and scalable data engineering.

**Status: early development.** The research protocol, data pipeline and performance benchmarks are planned. No scientific findings, trained models or scalability measurements are reported yet.

## Research question

How do daily motor activity patterns differ between individuals with depression and healthy controls?

This project investigates group-level associations using actigraphy data. It is not a clinical diagnostic tool, a causal study, or a study of first-onset depression or bipolar disorder.

## Data

The initial dataset is [Depresjon](https://datasets.simula.no/depresjon/). The original source, dataset version, access conditions, licence, citation and file checksums will be documented before analysis. The data have not yet been verified locally.

Raw participant-level data must not be committed to this public repository. Download instructions and a data dictionary will be provided after the source and usage conditions have been checked. No attempt will be made to identify participants.

## Proposed scientific workflow

1. Verify data provenance, permissions, schema and participant identifiers.
2. Validate timestamps, sampling intervals, duplicates, missingness and recording coverage.
3. Define inclusion criteria and preprocessing rules before inspecting group differences.
4. Extract daily and hourly activity features, with explicit handling of incomplete recording periods.
5. Compare groups at the participant level; report effect sizes, uncertainty and relevant limitations.
6. Document figures, methods, assumptions and reproducibility instructions.

Repeated observations within one participant are not independent. Zero recorded activity is not automatically equivalent to sleep. Any later predictive modelling must use participant-aware splitting and training-only preprocessing.

## Engineering architecture (planned)

```text
Source files
    -> schema and quality validation
    -> reproducible preprocessing
    -> partitioned analytical storage
    -> feature extraction
    -> statistical analysis
    -> reviewed figures and reports
```

The initial implementation will use Python and a small, testable baseline. Efficient columnar storage (Parquet) and SQL-based or lazy processing (e.g. DuckDB or Polars) will be evaluated as needed. Distributed processing with Apache Spark is an optional extension, justified by measured workload requirements rather than record count alone.

## Scalability and benchmarking

Scientific analysis and engineering benchmarks are separate activities.

| Target workload | Status |
| --- | --- |
| Original Depresjon dataset | Planned |
| 1 million records | Planned |
| 10 million records | Planned |
| 100 million records | Proposed stretch target, subject to available resources |

Benchmarks may use explicitly labelled synthetic data or suitable licensed real datasets. Synthetic observations are not evidence about human mental health.

Benchmark reports will record dataset size and schema, environment and hardware, code revision, elapsed time, throughput, peak memory, storage usage, correctness checks and applicable compute cost. No performance target is claimed as achieved before measurement.

## Reproducibility and repository layout

The following layout is proposed; directories and dependencies will be added when their implementation is ready.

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

A reproducible environment, pinned dependencies, setup instructions and automated tests will be added after the initial environment has been verified. Local and cloud execution are planned. No runnable pipeline is available yet.

## Privacy and research integrity

- Keep credentials, raw human data and sensitive research artifacts out of Git history.
- Review notebooks, logs and outputs before publication; ignore rules alone do not guarantee privacy.
- Report actual results, including unsuccessful experiments and limitations.
- Clearly distinguish planned work from verified findings and engineering tests.
- Document AI-assisted contributions and independently review generated code and scientific claims.

## Licence and citation

A software licence has not yet been selected. Dataset usage terms are separate from any future software licence. Formal dataset citation and citation metadata will be added after verification.

## Maintainer

Amir Nasr Esfahani — independent research-oriented learning project.
