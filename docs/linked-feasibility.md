# Linked outcome-blind feasibility

This candidate in-memory adapter combines the timestamp-only coverage
component, strict metadata audit and existing categorical design screen.
It requires explicit reference categories and positive integer support
thresholds. No threshold or common-window length is selected for human data.

Every metadata row is validated, including ineligible recordings. Recording
pairs must have exact one-to-one linkage to the supplied membership; duplicate,
unknown and missing keys fail. Membership itself must be independently verified
against the source archive. A mapping cannot establish original cohort
disjointness. All timestamp streams are exhausted before screening.

Coverage counts are summarized by cohort for the historical primary, relaxed
and seven-day rules and the explicitly requested strict window. The design
screen uses only primary-eligible recordings, not the strict-window subset.
If a cohort has no eligible recording, screening is blocked without fitting.
Passing is a component screening result, not scientific approval. No outcomes,
automatic selection, network or file-writing interface is provided. All
outputs, including aggregate counts and pass/fail, remain private.

Synthetic test command:

    uv run --no-sync python -B -m unittest discover -s tests -p test_linked_feasibility.py -v

The caller must prepare reviewed timestamp projections and canonical metadata
locally. No real-data adapter, permission decision or independent scientific
review is certified. See [local procedure](local-feasibility-procedure.md).
