# Participant-level aggregation

AI-assisted synthetic prototype. One validated stream represents one participant. Only complete naive calendar days with 1,440 unique minute observations enter the candidate primary mean. Partial days and wholly absent intervening dates are reported separately; no imputation. Dates outside the observed span are unknown. Participants with no complete day have an undefined mean and are excluded from numeric comparisons, with exclusion counts reported.

Each included day has equal duration; the participant mean weights its included minutes equally. Group means weight each eligible participant equally, not by recording duration. A synthetic example: a person with one day at activity 10 and a person with three days at 90 have equal-participant mean 50; pooling minutes yields 70 and answers a different question.

For synthetic sensitivity checks, pass `minimum_complete_days` to `summarize_participant`. The default is one. A higher threshold leaves coverage counters intact, including `included_minutes` on complete days, while suppressing the activity summaries below that threshold. Group aggregation then counts that recording as excluded. Choose and document any research threshold before examining group outcomes.

## Candidate coverage sensitivity

`summarize_coverage_sensitivity` includes complete days and interior dates with at
least 1,296 unique observed minutes by default. It excludes partial first and last
observed dates. Missing slots contribute neither activity nor denominator.
Observed zeros still contribute to both the denominator and zero count.
`minimum_eligible_days` counts days retained under this sensitivity rule.
`complete_days` and `incomplete_days` continue to describe the raw coverage.

Run the fixture with `python -B -m examples.synthetic_coverage`. Review the
[draft analysis contract](analysis_contract.md) before applying any rule to human data.

The 1,440-minute rule is an engineering choice, not validated eligibility. Review clock, DST, nonwear, coverage, minimum-day requirements and selection bias before real analysis. A complete day does not establish device wear. Zero is observed activity, not sleep. Verify identifier linkage and cohort membership; group comparison rejects repeated IDs across groups but cannot prove independence.

See [group comparison](group_comparison.md) and [data provenance](../data/README.md).
