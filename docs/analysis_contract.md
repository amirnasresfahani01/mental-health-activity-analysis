# Draft recording and analysis contract

Review this draft and freeze the decisions before computing real group outcomes.
The table describes the candidate rules. The locked procedure and observed results are summarized in the [aggregate report](depresjon-aggregate-report.md).

| Rule | Eligible dates | Recording eligibility |
| --- | --- | --- |
| Candidate primary | Exactly 1,440 unique observed minutes | At least one complete day |
| Coverage sensitivity | Complete dates and interior dates with at least 1,296 unique observed minutes | At least one eligible day |
| Duration sensitivity | Exactly 1,440 unique observed minutes | At least seven complete days |

Boundary dates are the first and last observed dates in a recording. Complete
boundary dates remain eligible. Wholly absent interior dates are counted
separately. No activity is imputed. Participant means use the observed minutes
retained by each rule. Group means weight eligible participants equally.

Before outcome analysis, verify one-to-one linkage and disjoint cohort membership
in approved local storage. Report eligibility counts and the amount of coverage
retained for each rule. Review selection effects from changing eligibility.

Timestamps are naive. A clock-change day can pass the relaxed coverage rule,
so review the device clock, timezone and DST conventions before deciding how
to handle such days. Keep wear status unknown when the recording provides no
wear flag. An observed zero, an unobserved minute and unknown wear status are
distinct. Do not infer sleep from activity counts.

The comparison is descriptive and uses one summary per participant. Report
group summaries, the condition-minus-control contrast, uncertainty and
limitations. Keep participant records, private audit output and human-data
analyses in approved local storage.
