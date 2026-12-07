# Exploratory between-group activity comparison

AI-assisted engineering prototype, tested on synthetic recordings only. Not a validated or preregistered clinical analysis. The primary Depresjon archive, exact licence, device clock, nonwear protocol and participant linkage have not been independently verified. No human data has been acquired.

## Estimand and independence

The candidate estimand is the difference of the mean of eligible participants' mean activity counts (condition minus control). Each eligible person has equal weight regardless of recording duration. See [participant aggregation](participant_summary.md) for the provisional 1,440-minute complete-day rule. Cross-group duplicate IDs are rejected, even for excluded people; canonical identifiers must be mapped and verified before real use. The identifier check cannot prove independence or correct linkage.

Report received, included and excluded participant counts, group means and sample SDs. If either group has no eligible participants, the mean difference is undefined. Report Hedges' g (standardized mean difference) using pooled within-group sample SD and the exact gamma-function small-sample correction J(df), where df = n_condition + n_control - 2. It is undefined when either group has fewer than two eligible people or the pooled SD is zero. Unequal variances or outliers can make a standardized effect misleading. Do not equate an observational difference with a treatment effect.

An exploratory 95% percentile bootstrap interval for the raw mean difference uses independent resampling of people within each group, with replacement, and 10,000 replicates and seed 2026 by default. Quantiles use linear interpolation at p*(B-1). The interval is suppressed if either group has fewer than 10 eligible participants or both groups are constant; this provisional guard does not guarantee nominal coverage. Small, skewed or selected samples can produce poor coverage. The bootstrap does not adjust for confounding, missingness, nonwear or selection bias. Before any real inference, review outcome, eligibility, distributions and sensitivity analyses with an appropriate research supervisor. No hypothesis tests, causal or diagnostic claims are made.

## Reproduction

From the repository root:

```sh
uv run --no-sync python -B -m unittest discover -s tests -v
uv run --no-sync python -B -m examples.synthetic_comparison
```

The end-to-end demo creates 24 synthetic recordings in memory, parses 60,480 minute rows, aggregates one mean per person and compares two groups of 12. Its known raw mean difference is -20 activity units. The constructed effect is not evidence about depression. See current CI results for the tested environments.

## Method references

- NIST Dataplot, Hedges' g statistic: https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/hedgeg.htm
- Hesterberg, *What Teachers Should Know About the Bootstrap: Resampling in the Undergraduate Statistics Curriculum* (2015), https://pmc.ncbi.nlm.nih.gov/articles/PMC4784504/ (limitations of percentile intervals for small samples).
- Primary dataset documentation: https://datasets.simula.no/depresjon/ and https://doi.org/10.5281/zenodo.1219550 (primary archive not obtained).
