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

All results are private by default. Even aggregate counts may be sensitive.
Passing the screen does not establish exchangeability or remove residual
confounding. Review sparse strata, leverage, influence and uncertainty
separately before proceeding. No real-data results are produced here.
