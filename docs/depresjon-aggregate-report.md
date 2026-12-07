# Depresjon exploratory activity comparison

- **Dataset** [Depresjon, Zenodo record 1219550](https://doi.org/10.5281/zenodo.1219550)
- **Scope** Independent, non-commercial descriptive analysis of minute-level wrist actigraphy.
- **Analysis implementation** [Revision `43d7de3`](https://github.com/amirnasresfahani01/mental-health-activity-analysis/tree/43d7de3bb63247a9a282c3ba0f703e54c5a8cb9b), CPython 3.12.14.

## Results

In this dataset, mean recorded activity was lower in the mixed depression
cohort than in controls. The condition-minus-control difference was **−44.54
activity counts per observed minute**. The participant-resampled percentile
bootstrap 95% interval was **−84.98 to −2.07**. The standardized difference
was **Hedges’ g = −0.535**.

| Cohort | Eligible / available recordings | Mean activity counts/min | Between-participant SD | Included days | Included minutes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mixed depression cohort | 23 / 23 | 166.09 | 71.17 | 359 | 516,960 |
| Control | 32 / 32 | 210.63 | 88.98 | 670 | 964,800 |

![The condition-minus-control estimate is −44.54 counts per minute, with a bootstrap 95% interval from −84.98 to −2.07.](assets/depresjon-activity-contrast.png)

The complete-day rule, the 90% interior-day sensitivity, and the seven-day
minimum sensitivity all retained the same participants and minutes. As a
result, the estimates and intervals were identical. These checks show that
the two specified rule changes did not alter the analyzed sample. They do
not establish robustness to other data handling or modeling choices.

## Analysis rules

1. Verify the archive and confirm one unique recording per metadata identifier.
   Use the source archive’s existing condition and control labels.
2. Use the timestamps as recorded and validate minute alignment, ordering,
   uniqueness, and consistency with each date. Exclude dates with the
   01:59-to-03:00 jump on the last Sunday in March as a conservative rule
   for a possible clock change. Five recording-days were excluded under each rule.
3. For the primary estimate, require 1,440 unique observed minutes per day
   and at least one retained day. For coverage sensitivity, also allow
   interior dates with at least 1,296 observed minutes. Partial first and
   last dates stay excluded. For duration sensitivity, keep the complete-day
   rule and require at least seven retained dates per recording.
4. Calculate each participant’s mean across their retained observations
   without imputing missing minutes. Weight participants equally within a
   cohort. Resample participants within cohorts for 10,000 bootstrap
   replicates using seed `2026`.

The analysis rules were recorded before computing group outcomes. The
[summarization code](../src/participant_summary.py),
[comparison code](../src/group_comparison.py), and
[synthetic coverage example](../examples/synthetic_coverage.py) are available
for inspection. The source archive and private analysis outputs remain in
local storage.

## Reproduce the aggregate results

Run from the repository root with the locked environment and the verified
Zenodo ZIP in approved local storage outside the checkout:

    uv run --no-sync python -B -m src.reproduce_depresjon --archive "<approved-local-archive-path>"

The command checks the exact archive SHA-256, validates metadata linkage and
recording fields, and emits cohort-level summaries. It reads the ZIP without
extracting files. Keep any redirected output in approved local storage.

An independent pandas and NumPy implementation matched the published
recording counts and coverage exactly. Means, standard deviations, contrasts,
standardized effects, and bootstrap bounds agreed within an absolute tolerance
of 1e-10 across all three rules. Public CI tests the implementation with
synthetic inputs.

## Interpretation and limitations

The comparison is unadjusted and describes this dataset. Differences in wear,
recording conditions or cohort characteristics could affect the estimate.
The device timezone and daylight-saving configuration are unknown. The clock
exclusion is based on the observed pattern. A recorded zero is observed
activity and does not establish sleep or device removal. The bootstrap interval
is approximate given the small cohorts.

The condition cohort includes depressive episodes from unipolar and bipolar
groups. The reported contrast combines them. It does not estimate a
bipolar-specific effect, establish causation, or evaluate a diagnostic tool.

## Sources and disclosure

- [Depresjon dataset on Zenodo](https://doi.org/10.5281/zenodo.1219550) and
  [publisher documentation](https://datasets.simula.no/depresjon/).
- Garcia-Ceja et al. (2018). *Depresjon: A Motor Activity Database of
  Depression Episodes in Unipolar and Bipolar Patients*.
  [ACM dataset paper](https://doi.org/10.1145/3204949.3208125).

The source dataset is licensed CC BY-NC 4.0 with research and educational
use conditions. This report includes cohort-level summaries. Code and report
preparation were AI-assisted under the maintainer’s direction.
