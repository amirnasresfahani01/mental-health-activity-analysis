# Candidate local metadata projection

The fabricated-fixture adapter reads a CSV with a caller-supplied exact
header, limited to provisional publisher field names. It projects only
number and explicitly selected age/gender fields. Other source fields,
including clinical scores and diagnosis codes, are discarded without
interpreting their values. CSV structural validity still matters.

No normalization, guessed missing tokens, age-band conversion or automatic
covariate selection occurs. The existing strict metadata validator checks
canonical strings, explicit FieldPolicy codes and exact membership linkage.
Malformed input, missing or duplicate rows, and unexpected columns fail
without returning partial results. The header order is checked exactly.

Returned rows contain identifiers and are private. No file writes, network
access, logging, or outcome fitting is provided. The source schema and code
policies must be independently verified before any authorized local use;
publisher field names alone do not certify actual archive headers.
Diagnosis-specific feasibility remains separate.

    uv run --no-sync python -B -m unittest discover -s tests -p test_metadata_projection.py -v

See [publisher metadata review](publisher-metadata-review.md) and
[local readiness](local-execution-readiness.md). Fabricated tests only.
