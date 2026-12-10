# Local scientific readiness checklist — draft

This checklist operationalizes the [covariate feasibility protocol](covariate-feasibility-protocol.md). It is not approval, a frozen analysis plan, or evidence that human-data checks have passed. All gates are pending local review. Do not execute human-data analysis in hosted CI or upload participant-level derivatives.

| Gate | Required private evidence | Stop condition |
| --- | --- | --- |
| G1: permissions and provenance | Verified usage terms, approved storage, archive checksum, authorized reviewer | Permission, storage or checksum unresolved |
| G2: linkage and eligibility | One-to-one metadata linkage, disjoint cohorts, existing complete-day rule | Unresolved linkage or eligibility discrepancy |
| G3: outcome-blind coding | Publisher definitions, missing/unknown/not-applicable distinctions, comparable age and gender coding | Coding inferred from numbers or incomparable cohorts |
| G4: design feasibility | Availability, overlap, category encoding, design rank, sparse categories and residual degrees of freedom | Insufficient support or unresolved coding |
| G5: plan freeze | Dated reviewed estimand, inclusion rules, complete-case policy, reference distribution for HC3 intervals, deviations policy | Outcome-dependent selection or missing approval |
| G6: implementation validation | Synthetic tests for chosen design, missingness and diagnostics | Failed tests or unreviewed implementation |
| G7: local execution and review | Private diagnostics, unadjusted complete-case contrast, adjusted estimate only if justified | Failed checks or scientific concerns |
| G8: disclosure review | Reviewed aggregate-only outputs and separate publication approval | Sensitive cells, identifiable derivatives or no approval |

## Diagnosis-specific branch

Keep this separate from the primary between-cohort analysis. Verify definitions,
applicability and sample support locally before inspecting outcomes. Control
placeholders must not be interpreted as diagnoses. The existing provisional
minimum of ten eligible participants for bootstrap intervals is not a privacy
threshold or a power calculation. Define a separate disclosure rule, estimand
and uncertainty method before any subgroup analysis. No subgroup results are
authorized here.

The [synthetic-tested diagnosis screen](diagnosis-feasibility.md) is available for future authorized local review. It does not replace these gates or approve publication.

## Private review record

Use a private local copy of the following fields; never commit completed records:
gate ID, status (pending/pass/blocked/not applicable), reviewer, review date,
private evidence reference, reason, unresolved items, and decision. Record
publisher definitions and actual cohort availability privately, without activity
outcomes during feasibility review. A status is not a substitute for evidence.
Do not place paths, identifiers, private counts or diagnostic breakdowns in Git.

## Decision boundary

The historical unadjusted aggregate report remains the reference. If age or
gender comparability or design support is inadequate, omit the adjusted estimate
rather than choosing a model after seeing outcomes. No causal, diagnostic,
first-onset or clinical claims follow. Unknown wear and device-clock settings
remain limitations. Independent review and local authorization are outstanding.
