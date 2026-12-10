# Covariate and diagnosis feasibility protocol (draft)

## Scope and gate

This is a proposed analysis plan, not a result or a frozen protocol. Review it against the publisher's metadata dictionary and the approved local archive before examining adjusted or subgroup outcomes. The published unadjusted participant-level contrast remains the reference. No new human-data analysis is performed by this document.

## Candidate metadata

| Field | Proposed role | Verification before use |
| --- | --- | --- |
| age | Candidate adjustment variable | Confirm whether values are ages, age bands or codes; do not convert categories to exact ages |
| gender | Candidate adjustment variable | Confirm coding, meaning, availability and overlap across cohorts |
| days | Recording description | Reconcile with validated retained days; not a default adjustment variable |
| edu, marriage, work | Exploratory contextual variables | Verify categories, comparable measurement and missingness; assess whether they may be consequences of illness |
| afftype | Possible within-condition grouping | Confirm diagnostic labels and applicability; never treat control placeholders as diagnoses |
| melanch, inpatient, madrs1, madrs2 | Clinical descriptors | Verify timing, coding and applicability; exclude from the primary between-cohort adjustment |

Do not infer coding from numeric values alone. Distinguish missing, unknown, not applicable and valid zero. No individual records or small-cell breakdowns belong in public outputs.

## Proposed adjusted estimand

Estimate an exploratory conditional association between cohort membership and participant mean recorded activity under the existing complete-day eligibility rule. Consider a parsimonious linear model with cohort, verified age representation and verified gender representation. The cohort coefficient is a conditional mean contrast under model assumptions, not a causal effect. Do not select covariates by their observed association with the activity outcome or by significance. Do not adjust automatically for recording duration, clinical severity, treatment or variables that could be consequences of illness.

## Outcome-blind feasibility gate

1. Confirm archive checksum and one-to-one metadata linkage using the existing reproduction implementation.
2. In approved local storage, verify field definitions and missing-value conventions with publisher documentation.
3. Examine availability, marginal distributions and overlap by cohort without inspecting activity outcomes.
4. Specify category encoding and reference levels; check design rank, sparse categories and residual degrees of freedom before fitting. The [design screen](design-feasibility.md#optional-joint-cell-support-screen) supports a prespecified per-cohort minimum within shared joint strata; the actual threshold remains undecided pending outcome-blind review.
5. Predefine complete-case eligibility. Compare the unadjusted contrast in the eligible complete-case sample with the original unadjusted reference to distinguish sample selection from model adjustment.
6. If comparable coding, overlap or sufficient sample support cannot be established, omit the adjusted estimate rather than silently changing the model.

Proposed reporting: coefficient in activity counts per minute, HC3 robust standard error and approximate 95% interval with the chosen reference distribution explicitly documented; report sample size and model diagnostics. Inspect residuals, leverage and influence in private. Any alternative model or sensitivity analysis must be labeled exploratory. A robust standard error does not remove confounding or establish causality.

## Diagnosis-specific feasibility

Verify diagnosis definitions and available sample sizes before outcomes are examined. Treat diagnostic categories as within-condition descriptive comparisons only unless a separate justified estimand is specified. The pooled reference does not establish a bipolar-specific effect. If a group has fewer than 10 eligible participants, withhold bootstrap intervals under the existing provisional guard; this is not a privacy guarantee or power calculation. Establish a separate disclosure review and minimum cell rule before any public subgroup reporting. No subgroup estimates are authorized by this draft.

The [outcome-blind diagnosis contrast screen](diagnosis-feasibility.md) supports a prespecified pair of condition-only categories and a separate control placeholder policy. Its actual thresholds, codebook and contrast remain pending local review; outputs are private.

A separate [synthetic exact-permutation reference](exact-contrast.md) illustrates discrete small-sample inference under exchangeability. It does not select a human-data uncertainty method or replace the disclosure gate.

The [synthetic sensitivity and multiplicity references](contrast-sensitivity.md) illustrate single-participant deletion diagnostics and Holm familywise adjustment. Their human-data use, hypothesis family and missing-test policy remain pending a frozen plan. Deletion ranges are not confidence intervals and must not guide selective exclusion.

## Acceptance criteria

- Document verified coding, availability and overlap privately.
- Freeze a dated analysis plan before inspecting adjusted outcomes.
- Preserve the existing unadjusted reference and report deviations.
- Validate any future implementation with synthetic fixtures before local human-data execution.
- Review aggregate outputs for privacy, uncertainty, limitations and scientific interpretation before publication.

Unknown wear status, device clock settings, recruitment differences and residual confounding remain limitations. No diagnosis, prediction of first onset or clinical recommendation follows from this analysis.
