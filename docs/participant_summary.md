# Participant-level aggregation

AI-assisted synthetic prototype. One validated stream represents one participant. Only complete naive calendar days with 1,440 unique minute observations enter the candidate primary mean. Partial days and wholly absent intervening dates are reported separately; no imputation. Dates outside the observed span are unknown. Participants with no complete day have an undefined mean and are excluded from numeric comparisons, with exclusion counts reported.

Each included day has equal duration; the participant mean weights its included minutes equally. Group means weight each eligible participant equally, not by recording duration. A synthetic example: a person with one day at activity 10 and a person with three days at 90 have equal-participant mean 50; pooling minutes yields 70 and answers a different question.

The 1,440-minute rule is an engineering choice, not validated eligibility. Review clock, DST, nonwear, coverage, minimum-day requirements and selection bias before real analysis. A complete day does not establish device wear. Zero is observed activity, not sleep. Verify identifier linkage and cohort membership; group comparison rejects repeated IDs across groups but cannot prove independence.

See [group comparison](group_comparison.md) and [data provenance](../data/README.md).
