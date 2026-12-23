# Engineering notes

Technical detail behind the [project overview](../README.md): verified checkpoints, synthetic metrics, architecture, benchmarks and the full documentation list. Checkpoints are historical records, not live counters.

## Research evidence at a glance

| Track | Verified evidence | Scope |
| --- | --- | --- |
| Human-data exploration | [Depresjon aggregate report](depresjon-aggregate-report.md) | Historical exploratory group comparison; no adjusted or diagnostic findings |
| Feature engineering | [Feature scaling benchmark](verified-feature-scaling.md) | Artificial recordings; up to 5.29x speedup on the reported workload |
| Synthetic ML | [Integrated evidence summary](comprehensive-synthetic-ml-report.md) | 80 fabricated vectors; fixed participant-aware evaluation |
| Statistical checks | [Permutation test](verified-label-permutation.md) · [Conditional bootstrap](verified-participant-bootstrap.md) · [Grouped full refit](verified-refit-bootstrap.md) | Artificial data; descriptive uncertainty, not clinical validation |
| Robustness | [Missingness and noise](verified-model-robustness.md) | Validation-only synthetic stress tests |

**Verified engineering checkpoint:** 363 tests passed per OS in [locked CI run 49431587716](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/49431587716) at PR 89 head `4f7a55adb475ed76524df0e4f30a7fb74fab41b5`. Seven historical synthetic experiments matched 13 reference snapshots per OS. Two fabricated ZIP scenarios matched across both OS. This is a historical checkpoint, not a live test counter.

### Synthetic evaluation highlights

| Metric | Value |
| --- | ---: |
| ROC AUC | 0.613125 |
| Average precision | 0.632685 |
| Brier score | 0.238319 |
| Label permutation p-value | 0.07 |

The permutation result does not cross the conventional 0.05 reference threshold. The grouped full-refit AUC percentile spread is 0.371469–0.740328; it is not a coverage-validated confidence interval. None of these synthetic metrics establishes performance on people.

[Read the complete evidence summary](comprehensive-synthetic-ml-report.md) · [Explore all figures](visual-gallery.md)

![Synthetic robustness profiles: missingness and standardized noise](assets/verified-model-robustness.svg)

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

Benchmark reports will record dataset size and schema, environment and hardware, code revision, elapsed time, throughput, peak memory, storage usage, correctness checks and applicable compute cost. No performance target is claimed as achieved before measurement. See [reviewed synthetic benchmark summary](benchmarks.md) for historical measurements, source fingerprints and limitations. CSV performance must be remeasured after parser refactoring.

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

For setup commands, see [Initial setup](../README.md#initial-setup).

## Technical documentation


- [Activity summary](activity_summary.md)
- [CSV validation](activity_csv.md)
- [Local-only archive preflight](data_preflight.md)
- [Participant-level aggregation](participant_summary.md)
- [Draft recording and analysis contract](analysis_contract.md)
- [Depresjon aggregate report](depresjon-aggregate-report.md)
- [Exploratory group comparison](group_comparison.md)
- [Synthetic performance measurements](benchmarks.md)
- [Hourly autocorrelation](activity_autocorrelation.md)
- [Spectral features](activity_spectrum.md)
- [Integrated synthetic feature extraction](integrated_features.md)
- [Single-pass feature extraction](single_pass_features.md)
- [Verified feature benchmark](verified-feature-benchmark.md): 4.66–5.22x speedup on a synthetic 43,200-row workload with exact output parity.
- [Verified feature scaling](verified-feature-scaling.md): 259,200 synthetic rows, 5.29x speedup with exact parity on one Ubuntu runner.
- [Verified synthetic ML evaluation](verified-synthetic-ml.md): overlapping artificial vectors, modest discrimination and documented errors.
- [Integrated synthetic ML evidence](comprehensive-synthetic-ml-report.md)
- [Research evidence navigation](research-evidence-index.md)
- [Research readiness report](research-readiness-report.md): verified engineering checkpoint and pending local scientific gates.
- [Integrated synthetic statistical review](synthetic-statistical-review.md): diagnosis screening, exact contrast, deletion sensitivity and multiplicity.
- [Engineering release candidate](engineering-release-candidate.md): scope, verified baseline and outstanding gates.
- [Dependency security audit](dependency-security.md): exact locked PyPI versions checked against OSV.
- [Engineering completion report](final-engineering-report.md): verified release-candidate evidence and outstanding gates.
- [Scientific readiness checkpoint](scientific-readiness-checkpoint.md): completed planning and pending local gates.
- [Local execution readiness](local-execution-readiness.md): verified fabricated scenarios; local gates pending.
- [Archive pipeline readiness](archive-pipeline-readiness.md): verified end-to-end fabricated ZIP and local scientific handoff.
- [Next task](NEXT_TASK.md)
