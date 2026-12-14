# Targeted literature methods review — December 2026

Technical planning notes, not a systematic review, manuscript, frozen protocol,
or new human-data analysis. Sources were selected for relevance; novelty is
not established. Published results below are not independently reproduced here.

| Source | Methodological relevance |
| --- | --- |
| [2010 original study](https://pubmed.ncbi.nlm.nih.gov/20507606/) | Clinical group comparisons of recorded motor activity |
| [2018 dataset](https://datasets.simula.no/depresjon/) | Publisher describes leave-one-patient-out evaluation |
| [2019 feature extraction](https://doi.org/10.3390/diagnostics9010008) | Statistical features and random forest |
| [2020 night/day comparison](https://doi.org/10.3390/diagnostics10030162) | Temporal activity representations |
| [2024 seasonality](https://doi.org/10.1371/journal.pmen.0000124) | Regression incorporating age, sex, group and daylight variables |
| [2025 explainable AI](https://doi.org/10.2196/72038) | ADASYN, statistical features, SHAP and LIME |
| [2026 temporal segmentation](https://doi.org/10.1007/s44163-026-01574-9) | Section 3.7 compares conventional and participant-grouped validation |
| [2026 subject-aware evaluation](https://www.mdpi.com/1999-4893/19/10/872) | Nested LOSO, recording duration and sensitivity analyses |

## Design implications

The 2026 temporal segmentation study reports F1 0.817 under conventional
stratified folds and 0.744 under subject-grouped folds for its comparison.
This is a 0.073 absolute difference, not a universal leakage correction.

The 2026 subject-aware study (section 5.5) reports mean nested accuracy
0.825, a duration-only random forest accuracy of 0.782 and nested accuracy
0.691 when recordings are restricted to the first 12 days. Truncation also
reduces available observations, so the change cannot isolate a duration effect.
These are reported results on the same source cohort, not external replication.

The [2026 systematic review](https://doi.org/10.2196/85319) identifies
limited rigorous external validation as a barrier. Subject-disjoint
evaluation and age/sex adjustment already appear in the literature; neither
should be presented as novel by itself.

## Proposed local feasibility questions

- Is recording duration related to group or eligibility? Record evidence
  privately without examining activity outcomes.
- Can a common observation window be defined using coverage rules alone?
  Do not adopt a particular day count simply because it yields better results.
- Can a duration-only comparator and activity-only model be prespecified
  if prediction is later justified? Keep all tuning within training participants.
- Can an adjusted participant-level contrast be justified given coding,
  overlap, sparse strata, and residual degrees of freedom?

These questions supplement, not replace, the [draft protocol](covariate-feasibility-protocol.md)
and [local gates](local-scientific-readiness.md). No duration threshold,
covariate set, prediction task or analysis is approved by these notes.
No human records, individual predictions or participant identifiers are
included. External validity and independent review remain open.
