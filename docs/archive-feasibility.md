# End-to-end fabricated archive feasibility

The candidate chain accepts an immutable bounded byte snapshot and an
explicit SHA-256 digest. It checks the provisional archive layout, declared
and actual expanded sizes, and member CRCs before interpreting CSV contents.
It then reconciles metadata with recording membership, projects only
timestamps and selected primary covariates, and calls the existing linked
design screen. One timestamp projection is retained at a time. No extraction,
filesystem writes, network access, outcome calculations or public release
interface is provided.

The demonstration constructs 16 invented recordings with 2,880 minutes
each (46,080 minute rows), in two scenarios: balanced and calendar gap.
The regression tests compare these results against the previously verified
in-memory scenarios and exercise changed discarded values, invalid digest,
missing metadata, a late malformed timestamp, and corrupted member CRC.
These six tests passed on Windows and Ubuntu in PR 89; see the [verified readiness report](archive-pipeline-readiness.md).

    uv run --no-sync python -B -m examples.synthetic_archive_feasibility
    uv run --no-sync python -B -m unittest discover -s tests -p test_archive_feasibility.py -v

The example computes its own digest only for invented bytes. Actual source
provenance requires an independently verified digest and permission decision.
The component does not obtain a real archive, establish its schema, or
certify its clock conventions. Byte limits are not measured peak-memory
limits or a complete defense against hostile ZIP files. The actual local
execution environment and scientific gates remain unverified. Keep all
real projections and reports private. See [local readiness](local-execution-readiness.md).
