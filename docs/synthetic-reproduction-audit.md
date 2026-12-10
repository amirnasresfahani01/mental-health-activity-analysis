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
snapshots are never rewritten automatically. Results pending verified CI.
Only fabricated input is used. No new dependencies.
