# Engineering completion report — release candidate

This report closes the current engineering work package, not the scientific
study. The package metadata remains 0.1.0; no package release, version tag,
licence decision, manuscript or clinical validation is implied.

## Verified baseline

Evidence is from PR 74, head `49d4bfc3c0efcc38c0c692df5d3c9f03a4f1c082`,
merged as `709fe62b9bfae3577727ef5068e392e026dc2633`. These are historical observations, not live counters.

| Check | Result | Source |
| --- | --- | --- |
| Locked regression suite, Ubuntu 24.04 | 316 passed, 2.586 s | [Job 150395530380](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48902114376/job/150395530380) |
| Locked regression suite, Windows 2025 | 316 passed, 4.630 s | [Job 150395529874](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48902114376/job/150395529874) |
| Repository checks | Passed | [Run 48902114459](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48902114459) |
| Historical synthetic reproduction | Seven experiments, 13 comparisons per OS, all passed | [Run 48902114376](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48902114376) |
| Maximum absolute numerical difference | 5.551115123125783e-17, tolerance 1e-12 | Same locked run |
| Exact PyPI advisory query | Four packages, no returned advisory IDs | Ubuntu job above |
| Runtime and lock consistency | Passed on both OSes | Same locked run |

Environment: CPython 3.12.16, uv 0.13.13, NumPy 2.5.5, pandas 3.1.2,
python-dateutil 4.0.0 and tzdata 2026.6.

## Engineering milestones

| PR | Deliverable |
| --- | --- |
| [70](https://github.com/amirnasresfahani01/mental-health-activity-analysis/pull/70) | Tracked-path policy guard |
| [71](https://github.com/amirnasresfahani01/mental-health-activity-analysis/pull/71) | Engineering release candidate and scope |
| [72](https://github.com/amirnasresfahani01/mental-health-activity-analysis/pull/72) | Exact Python patch upgrade and independent runtime checks |
| [73](https://github.com/amirnasresfahani01/mental-health-activity-analysis/pull/73) | Version-specific OSV query and offline tests |
| [74](https://github.com/amirnasresfahani01/mental-health-activity-analysis/pull/74) | Aligned setup documentation, independent restore steps and runtime consistency tests |

The first PR 72 locked run failed on Ubuntu because the runtime assertion
still expected the old Python patch version. A Windows job also logged that
assertion failure without stopping. The corrected workflow separated runtime
checks from the regression suite and passed on both OSes. PR 74 separated
the remaining restore commands and added consistency tests.

## Research evidence and boundaries

The [historical aggregate report](depresjon-aggregate-report.md) is the
human-data exploratory reference. No new human-data analysis is performed
or authorized by this report.

The [synthetic ML report](comprehensive-synthetic-ml-report.md) describes
80 artificial feature vectors: ROC AUC 0.613125, average precision
0.632685, Brier score 0.238319, permutation p = 0.07. The grouped full-refit
AUC percentile spread (0.371469–0.740328) is descriptive, not a
coverage-validated confidence interval. The [synthetic statistical review](synthetic-statistical-review.md)
and [adjustment example](synthetic-adjustment.md) demonstrate methods only.
The [feature scaling benchmark](verified-feature-scaling.md) observed 5.29x
speedup on one artificial workload; no general speed guarantee follows.

## Reproduction and safeguards

Use the [setup instructions](../README.md#initial-setup), the
[release candidate](engineering-release-candidate.md), the
[reproduction audit](synthetic-reproduction-audit.md), the
[tracked-path guard](release-quality-gate.md) and the
[dependency audit](dependency-security.md). Do not use hosted CI for human data.

## Open gates

- Full content and historical file review, commit identity privacy,
  PNG metadata and independent visual inspection remain unresolved.
- OSV matches are time-dependent and limited to the queried PyPI packages;
  CPython, uv, Actions and bundled native code require separate review.
- Local restoration and independent scientific review remain unverified.
- All eight [local scientific gates](local-scientific-readiness.md) remain
  pending; follow [NEXT_TASK](NEXT_TASK.md), starting with permissions,
  linkage and outcome-blind feasibility. Freeze a justified design before
  any adjusted analysis, and obtain disclosure approval separately.
- No licence, tag, publication or clinical claim is authorized.

Human recordings, participant-level derivatives, private review records
and credentials must remain outside the public repository. Do not expand
synthetic features without a scientific requirement.
