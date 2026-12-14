# Publisher metadata review — draft

Source: [Simula Depresjon dataset documentation](https://datasets.simula.no/depresjon/),
retrieved through indexed publisher text on 14 December 2026.
Dataset paper: [Garcia-Ceja et al., 2018](https://doi.org/10.1145/3204949.3208125).
The direct publisher and Zenodo record requests were unavailable in this
review; the archive was not opened. These notes describe published semantics,
not observed archive values or a verified local codebook.

| Field | Publisher semantics (paraphrased) | Proposed analysis role |
| --- | --- | --- |
| number | Participant key | Private linkage only; never a predictor |
| days | Measurement duration in days | Coverage review, not default adjustment |
| gender | 1 female; 2 male | Candidate categorical covariate |
| age | Age bands | Candidate categorical covariate |
| afftype | 1 bipolar II; 2 unipolar depression; 3 bipolar I | Separate condition-only feasibility |
| melanch | 1 melancholia; 2 absent | Clinical description only |
| inpatient | 1 inpatient; 2 outpatient | Clinical description only |
| edu | Banded education duration | Contextual exploration only |
| marriage | 1 partnered (married/cohabiting); 2 single | Contextual exploration only |
| work | 1 employed/student; 2 unemployed, on sick leave or pension | Contextual exploration only |
| madrs1 | MADRS at recording onset | Clinical description only |
| madrs2 | MADRS at recording end | Clinical description only |

## Unresolved definitions

The publisher text does not establish exact age or education band boundaries,
missing-value tokens, control placeholders, cohort-specific availability,
or the exact convention for counting days. Do not infer these from numeric
codes or a secondary implementation. Do not equate missing clinical
ratings with zero or infer diagnosis from a control placeholder.
The gender field is named as in the source; its collection method and
construct comparability require review. No category recoding is frozen.

## Local review record

After permission and provenance checks, an authorized reviewer must privately
record for each field: exact archive header, source definition, observed
type and allowed values, verified missing/unknown/not-applicable mapping,
cohort availability, comparability, proposed encoding, reference category,
and pass/blocked decision. Keep private counts, identifiers and examples
outside Git. Review without activity outcomes. Unknown coding blocks use;
do not silently coerce or impute. Age bands must not become exact ages.
For diagnosis, confirm condition-only applicability and prespecify support
and disclosure rules before any subgroup outcomes.

## Permission boundary

The publisher asks users to cite the dataset study. This is not sufficient
to establish permission for a particular analysis or disclosure. Verify
the versioned archive terms and approved storage using [provenance](../data/README.md)
before local access. The current review does not certify G1 or G3.
Follow the [local scientific gates](local-scientific-readiness.md) and
[feasibility protocol](covariate-feasibility-protocol.md). No new human-data
results, frozen protocol, or publication approval follow.
