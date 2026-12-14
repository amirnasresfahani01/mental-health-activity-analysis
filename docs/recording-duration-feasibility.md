# Recording duration and coverage feasibility — draft

This is an outcome-blind planning supplement to the [recording contract](analysis_contract.md)
and [covariate protocol](covariate-feasibility-protocol.md). It does not replace
the historical aggregate analysis, authorize human-data execution, or freeze
a new analysis. The motivation is documented in the [literature methods review](literature-methods-review.md).

## Distinguish exposure and coverage

For each locally authorized recording, distinguish elapsed calendar span,
unique recorded minutes, complete calendar dates, wholly absent interior
dates and partial boundary dates. A complete date has exactly 1,440 unique
observed minutes after timestamp validation. Reconcile metadata days with
these quantities without assuming the publisher used the same definition.
Do not infer wear time or sleep from recorded zeros.

## Proposed outcome-blind review

1. Pass permission, archive integrity and linkage gates before opening local
   recordings. Restrict the feasibility view to validated timestamps, cohort,
   eligibility and approved metadata, excluding activity values and outcomes.
2. Describe coverage and duration distributions by cohort privately, including
   missing dates, boundary effects and differences between elapsed and observed
   time. Do not publish individual records or small cells.
3. Preserve the existing primary and sensitivity eligibility rules. Record
   the eligible cohort counts and reasons for exclusion for each candidate rule.
4. Consider a common calendar observation window starting at the first
   complete observed date. A proposed window of K calendar dates includes
   absent dates; it is not the first K available complete dates. Require every
   date to satisfy the complete-day rule for this strict candidate sensitivity.
   K is deliberately unspecified until local outcome-blind review.
5. Predefine minimum support, coverage, treatment of clock changes and
   the decision rule for choosing K before inspecting activity outcomes.
   If a defensible window is not feasible, omit the sensitivity analysis.
   Never search over K for a larger effect or better predictive accuracy.

## Separate sample selection from observation-window changes

If a common-window sensitivity is later approved, compare three contrasts:
A, historical full-eligible reference; B, all eligible observed complete days
for the window-eligible subset; C, the fixed common window for that same subset.
Each contrast weights participants equally. B minus A describes a change
associated with sample selection; C minus B describes a change associated
with restriction of observations within the selected sample. Neither is a
causal decomposition. Record sample membership privately and use paired
participant-aware uncertainty methods if estimating differences between
contrasts; do not subtract marginal interval endpoints.

## Prediction is a separate question

If prediction is later scientifically justified and approved, prespecify
a recording-duration-only comparator, an activity-only comparator with
duration and coverage proxies excluded, and a common-window sensitivity.
Use identical eligible participants and subject-disjoint outer splits for
paired comparisons; tune and preprocess within training participants only.
A duration-only signal may reflect recruitment or measurement processes,
not a clinical biomarker. Restricting windows does not guarantee removal of
all measurement bias.

## Stop and disclosure conditions

Stop for unresolved permissions, linkage, timestamp validity, device-clock
interpretation, insufficient support or an unapproved design. Keep all
human metadata, individual summaries and completed feasibility records
in approved local storage. All eight [scientific gates](local-scientific-readiness.md)
remain pending. No new human-data findings or disclosure are authorized.
