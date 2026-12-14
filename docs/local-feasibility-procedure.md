# Local outcome-blind feasibility procedure — draft

This operational guide coordinates existing tools and protocols. It is not
authorization to access human records, a frozen plan, or evidence that any
scientific gate has passed. Run human-data checks only in approved encrypted,
access-restricted local storage, never hosted CI or chat.

## Sequence and acceptance evidence

| Stage | Action | Private acceptance evidence |
| --- | --- | --- |
| G1 | Verify terms, approved storage, authorized reviewer and archive integrity | Dated permission decision, source and digest verification |
| G2 | Validate archive structure, exact metadata linkage and disjoint cohort membership; review timestamp eligibility | Reconciled linkage and coverage checks; unresolved discrepancies block progression |
| G3 | Review publisher definitions and observed coding without activity outcomes | Reviewed field dictionary with distinct missing, unknown and not-applicable states |
| G4 | Screen eligibility, complete-case availability, joint support, rank and residual degrees of freedom | Justified thresholds and reviewed diagnostics; no outcome model |
| G5 | Freeze the estimand, encoding, reference levels, eligibility, uncertainty and deviation policy | Dated approved plan, before adjusted outcomes |
| G6 | Validate the chosen implementation on fabricated fixtures | Reviewed synthetic test results for the actual chosen design |
| G7 | Execute the approved analysis locally | Private diagnostics and comparison with historical reference |
| G8 | Review disclosure and interpretation | Separate approval of non-sensitive aggregate outputs |

G1–G4 are feasibility, not analysis. G5–G8 remain distinct decisions.
Do not skip a failed gate. Record a blocked decision rather than silently
changing eligibility, pooling categories or selecting another model.

## Environment and read-only preflight

From an isolated clean checkout, use the [locked setup instructions](../README.md#initial-setup).
After G1 authorization, follow [archive preflight](data_preflight.md):

    uv run --no-sync python -B -m src.archive_inventory "<approved-local-archive-path>"

Compare the private archive against the published digest and size as described
in [provenance](../data/README.md). A successful inventory does not establish
permissions, correct linkage or cohort labels. Keep real output private.
Do not run the historical outcome reproduction command as a feasibility step:
it computes activity summaries. Use a reviewed outcome-blind local view
containing only validated timestamps, eligibility and authorized metadata.
This document does not supply or certify a complete real-data adapter.

## Outcome-blind design review

Use the [publisher metadata review](publisher-metadata-review.md),
[covariate protocol](covariate-feasibility-protocol.md) and
[duration supplement](recording-duration-feasibility.md).
Resolve metadata semantics before constructing FieldPolicy mappings.
Determine support thresholds, reference levels and a defensible decision rule
before using the design screen; no threshold is selected here.
The [design screen](design-feasibility.md) checks exact overlap and optional
joint-cell support; its defaults are provisional. Review rank, collinearity,
residual degrees of freedom and missingness without activity outcomes.
A passing screen is not proof of sufficient power or lack of confounding.
A separate [diagnosis screen](diagnosis-feasibility.md) requires verified
condition-only codes and disjoint control placeholders. Do not select a
diagnostic contrast from observed outcome differences.

The following commands exercise invented fixtures only:

    uv run --no-sync python -B -m unittest discover -s tests -p test_design_feasibility.py -v
    uv run --no-sync python -B -m unittest discover -s tests -p test_diagnosis_feasibility.py -v

These tests validate components, not the actual local archive or selected design.

## Private evidence record

Maintain a dated record outside the repository with gate, status, reviewer,
software revision, private evidence reference, decision, unresolved items and
next permitted action. Keep identifiers, counts, diagnostic breakdowns, local
paths and logs private, even if a screen emits only aggregate counts.
Do not upload a completed checklist. Use the existing
[readiness checklist](local-scientific-readiness.md) for all eight gates.

If comparable coding, common support or an approved design cannot be
established, omit the adjusted estimate. Preserve the historical unadjusted
reference. No causal, diagnostic or clinical claim is authorized.
