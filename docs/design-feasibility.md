# Outcome-blind design feasibility

The categorical design screen checks complete-case counts, exact joint
covariate overlap, indicator-matrix rank and residual degrees of freedom.
It does not fit an outcome model. The design includes an intercept, cohort
indicator and reference-coded main effects for explicitly approved age and
gender categories. No interactions or continuous covariates are implemented.

Run synthetic tests from the repository root:

    uv run --no-sync python -B -m unittest discover -s tests -p test_design_feasibility.py -v

The example categories are invented, not the Depresjon codebook. Before
local application, verify coding, applicability, eligible participants and
reference levels, and freeze the analysis plan. Supply only eligible cohort
membership and its matching metadata. The default minimum of ten complete
cases per cohort and ten residual degrees of freedom are provisional,
conservative screening thresholds; neither guarantees power, privacy,
precision or valid inference. The exact overlap rule deliberately flags
any complete case without a matching covariate combination in the other
cohort. Failure does not justify automatic trimming or changing the estimand.

## Optional joint-cell support screen

Set `minimum_per_shared_stratum` to a positive integer before inspecting outcomes.
The default of one preserves the earlier exact-overlap screen. For each shared
joint age/gender combination, the screen flags a stratum if either cohort has
fewer complete cases than the configured threshold. It reports the number of
flagged shared strata and a failure reason without exposing their codes. For
example, an invented design with one person per joint cell in one cohort and
three in the other has exact overlap and can have full rank, yet fails a
threshold of two. This threshold is not selected for Depresjon, and is not a
power, inference, or privacy guarantee. Unshared strata continue to fail the
original overlap gate. No automatic trimming, pooling or model selection.

All results are private by default. Even aggregate counts may be sensitive.
Passing the screen does not establish exchangeability or remove residual
confounding. Review sparse strata, leverage, influence and uncertainty
separately before proceeding. No real-data results are produced here.
