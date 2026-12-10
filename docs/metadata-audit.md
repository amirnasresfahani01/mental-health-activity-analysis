# Outcome-blind metadata audit

The module `src/metadata_audit.py` provides a reusable categorical metadata
validation function. It does not read the Depresjon archive, fit a model,
or determine whether a variable is an appropriate adjustment covariate.

## Synthetic verification

From the repository root:

```sh
uv run --no-sync python -B -m unittest discover -s tests -p test_metadata_audit.py -v
```

The tests use invented participant identifiers and invented category codes.
Those codes are not a Depresjon codebook.

## Local integration requirements

Before connecting the audit to human data:

1. Verify the archive and metadata linkage with the existing reproduction tools.
2. Review publisher definitions and construct explicit FieldPolicy objects.
3. Verify that each category has a comparable meaning in both cohorts.
4. Keep all audit results in approved private storage. Marginal category counts
   and overlap categories can disclose sensitive information in small samples.
5. Review joint covariate overlap, complete-case eligibility, design rank and
   residual degrees of freedom separately before fitting any adjusted model.

The current function reports marginal overlap, not joint overlap or statistical
power. It accepts categorical strings; continuous-variable feasibility
requires a separately specified procedure. The module does not automatically
freeze the protocol or authorize publishing any human-data results.

## Policy and input boundary

Policies require immutable frozensets of canonical string codes. Membership
identifiers must be nonempty canonical strings; identifiers are never silently
trimmed or coerced. Field values are trimmed before classification as in the
original contract. Unknown codes, invalid policy objects and incomplete linkage
fail closed. The audit accesses only the identifier and explicitly approved
fields, and the synthetic guarded-row test checks this boundary.

The output includes category codes and counts, not individual records.
It remains private even if identifiers are absent. These safeguards cannot
verify the publisher's definitions or replace local scientific review.
