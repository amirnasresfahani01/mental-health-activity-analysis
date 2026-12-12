# Engineering release candidate — V1.0 scope

Status: candidate for a stable research-engineering milestone, not a released
package, clinical product, manuscript or approved human-data analysis.
The package metadata remains 0.1.0. No version tag or licence change is made.

## Verified baseline

Reviewed PR 70, exact head `a1dec299e6376142e25db30ddf1ca256e26fa5d2`,
merged as `ac482b4ba4812c441f2ef7f0b47ea7614a3d8615`.

| Check | Evidence |
| --- | --- |
| Locked environment | [Run 48872688242](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48872688242): 309 tests without skips on each OS |
| Standard-library checks | [Run 48872688055](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48872688055): 309 discovered, 72 skipped per OS |
| Tracked paths | 219 checked, zero rejected per OS in the repository checks |
| Historical reproduction | Seven artificial experiments, 13 snapshot comparisons per OS, maximum difference 5.551115123125783e-17 |
| Feature extraction | [Synthetic scaling benchmark](verified-feature-scaling.md): observed 5.29x speedup on one workload |

These are historical source-run observations, not live counters.

## Updated engineering evidence

PR 72 upgraded CPython to 3.12.16. PR 73 added the [locked dependency audit](dependency-security.md). [CI run 48900894864](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48900894864), exact head `1a935da9c28eb37c790042558e42c09e1af4942a`, verified 314 tests per OS and 13 historical synthetic snapshot comparisons per OS, with maximum difference 5.551115123125783e-17. The live OSV query returned no advisory matches for the four locked PyPI packages at that time. This is not a security guarantee.

See the [engineering completion report](final-engineering-report.md) for the later PR 74 evidence and remaining gates.

## Engineering scope

- [Data provenance](../data/README.md) and local-only archive handling.
- [Feature extraction](single_pass_features.md) and synthetic benchmarks.
- [Synthetic ML evidence](comprehensive-synthetic-ml-report.md), including
  label permutation, bootstrap and validation stress.
- [Synthetic statistical review](synthetic-statistical-review.md), including
  diagnosis feasibility, exact permutation reference and Holm adjustment.
- [Integrated adjustment](synthetic-adjustment.md), [collinearity](design-collinearity.md)
  and [HC3 covariance](adjusted-regression.md).
- [Reproduction audit](synthetic-reproduction-audit.md) and
  [tracked-path guard](release-quality-gate.md).

## Reproduce

From the repository root in an isolated locked environment:

    uv lock --check
    uv sync --locked --python 3.12.16 --no-python-downloads
    uv pip check
    uv run --no-sync python -B -m examples.audit_locked_dependencies
    python -B -m src.repository_guard
    uv run --no-sync python -B -m unittest discover -s tests -v
    uv run --no-sync python -B -m examples.audit_synthetic_reproduction
    uv run --no-sync python -B -m src.synthetic_adjustment
    uv run --no-sync python -B -m examples.synthetic_statistical_review --check

## Remaining gates and explicit exclusions

The [historical aggregate report](depresjon-aggregate-report.md) remains
the only human-data outcome evidence in scope. All eight
[local scientific gates](local-scientific-readiness.md) remain pending.
Independent review, permission verification, codebook review, design freeze,
approved local execution and disclosure review are required before new
human-data results. No diagnosis or causal claims are supported.

The path guard does not inspect contents or history. Complete content review, historical file content review, broader supply-chain audit, independent visual review and local restoration remain outstanding. The version-specific PyPI advisory check is implemented; its scope is limited. No software licence is selected.
A package release, version tag and manuscript publication are not authorized
by this document. Do not upload human recordings or private derivatives.
Follow [NEXT_TASK](NEXT_TASK.md) rather than expanding synthetic features
without a scientific requirement.
