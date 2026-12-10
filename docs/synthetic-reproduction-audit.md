# Synthetic reproduction audit

Recompute seven artificial experiments and compare aggregate outputs against
the committed historical snapshots: baseline, split sensitivity, label
permutation, conditional bootstrap, missingness, feature noise, grouped refit.
Require matching object keys and sequence lengths; exact integral values and
non-numeric fields; finite fractional numeric values within absolute 1e-12.
The historical baseline comparison excludes later optional explanation fields
because they were absent at that checkpoint. The audit does not replace tests
of those fields, raw-data review, benchmark reproduction or clinical validation.

Run in the existing locked environment:
`uv run --no-sync python -B -m examples.audit_synthetic_reproduction`.

The audit is executed in locked CI on both systems. A mismatch fails execution;
snapshots are never rewritten automatically. The first audit passed on both systems in [CI run 48458627588](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48458627588), head `84480ea97a1b1fa0108661045e97ca2eea90f95f`: 236 tests per OS and all 13 comparisons per OS passed; maximum difference 5.551115123125783e-17.
Only fabricated input is used. No new dependencies.

## Consolidated CI execution

The audit now computes each of the seven experiments once and emits their
original aggregate JSON payloads after all snapshot comparisons succeed.
The baseline retains optional curves, coefficients and permutation importance
in the emitted payload; only the historical baseline subset is compared.
Individual example commands remain available. Full tests, fresh locked
restore, lockfile parity and benchmarks remain enabled. This removes seven
redundant experiment invocations per runner, not scientific checks. Observed log spans in [before run 48458627588](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48458627588) and [after run 48459462112](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48459462112) were 25.016 to 14.219 seconds on Ubuntu and 64.267 to 43.910 seconds on Windows. The after run passed 237 tests and 13 comparisons per OS, with all seven aggregate payloads emitted. These are first-to-last log timestamp spans from one pair of runs, not controlled timing estimates or billing measurements. No cost savings are claimed.
