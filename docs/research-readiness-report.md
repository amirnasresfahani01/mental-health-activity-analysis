# Research readiness — verified engineering checkpoint

**Decision:** The synthetic engineering pipeline is reproducible in the verified locked CI environments. Human-data adjusted analysis remains blocked pending local outcome-blind feasibility review and independent scientific review. This report is not a manuscript, clinical validation, or authorization to analyze or publish human data.

## Evidence register

| Evidence area | Status | Source |
| --- | --- | --- |
| Historical human-data aggregate contrast | Exploratory, previously reproduced | [Aggregate report](depresjon-aggregate-report.md) |
| Streaming feature extraction | Verified artificial benchmark; 5.29x observed speedup at 259,200 rows | [Scaling report](verified-feature-scaling.md) |
| Synthetic classification | Fixed five-fold evaluation on 80 fabricated vectors; AUC 0.613125 | [Integrated report](comprehensive-synthetic-ml-report.md) |
| Label permutation | 199 permutations; upper-tail p = 0.07 | [Permutation report](verified-label-permutation.md) |
| Uncertainty | Conditional and grouped-refit percentile spreads; no coverage guarantee | [Refit report](verified-refit-bootstrap.md) |
| Robustness | Validation-only missingness and numerical perturbation | [Robustness report](verified-model-robustness.md) |
| Reproduction audit | Seven experiments, 13 historical comparisons per OS, maximum difference 5.551115123125783e-17 | [Audit report](synthetic-reproduction-audit.md) |
| Locked environment | 237 tests passed per OS at reviewed PR 59 | [CI run 48460901058](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48460901058) |

The cited locked run used PR head `4b104514e4b3c596556a3c638244b3493e8d454f`; jobs 148860731318 (Windows 2025) and 148860731653 (Ubuntu 24.04). Both jobs reported 237 successful tests and all seven audit entries. The counts are historical, not live badges.

## Reproducibility and performance

The locked environment uses CPython 3.12.14, uv 0.13.13, NumPy 2.5.5 and pandas 3.1.2. Fresh restore, lockfile-byte checks, full tests and synthetic benchmarks remain in CI. The consolidated audit replaces seven redundant experiment invocations per runner while retaining seven aggregate evidence payloads and all historical comparisons.

Observed first-to-last log spans were 25.016 to 14.219 seconds on Ubuntu and 64.267 to 43.910 seconds on Windows in the two runs linked from the audit report. These are uncontrolled observations, not a guarantee of runtime improvement or measured cost savings.

## Human-data readiness decision

All eight gates in the [local scientific readiness checklist](local-scientific-readiness.md) remain pending: permissions and provenance; linkage and eligibility; outcome-blind coding; design feasibility; plan freeze; implementation validation for the chosen adjusted design; local execution; disclosure review.

The historical unadjusted contrast remains the reference. The immediate scientific task is the [outcome-blind feasibility review](NEXT_TASK.md), with the [draft protocol](covariate-feasibility-protocol.md). No adjusted result, subgroup finding, diagnostic claim or causal effect is established. Do not select covariates after inspecting adjusted outcomes. Do not upload human recordings, participant-level derivatives, private review records or diagnostic breakdowns to hosted systems.

## Reproduce the engineering checks

From the repository root in an isolated locked environment:

```sh
uv lock --check
uv sync --locked --python 3.12.14 --no-python-downloads
uv pip check
uv run --no-sync python -B -m unittest discover -s tests -v
uv run --no-sync python -B -m examples.audit_synthetic_reproduction
```

These are synthetic engineering checks only. Follow [data provenance](../data/README.md) for local handling requirements. Independent scientific review, local authorization, protocol freeze and publication approval remain outstanding.
