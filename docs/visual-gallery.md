# Visual research gallery

## Observed dataset comparison

![Published aggregate Depresjon contrast](assets/depresjon-activity-contrast.png)

See the [aggregate report](depresjon-aggregate-report.md) for the observed results, independent reproduction, provenance and limitations.

## Synthetic feature verification

![Synthetic hourly activity profiles](assets/synthetic-activity-profiles.svg)

The figure uses two explicitly invented fixtures of three complete days each. Both repeat the same daily profile, so both have IS = 1, even though their within-day variability differs. The alternating fixture demonstrates why stability and fragmentation are different dimensions.

| Fixture | M10 | L5 | RA | IS | IV |
| --- | ---: | ---: | ---: | ---: | ---: |
| Repeated daily pattern | 200 | 20 | 0.818 | 1.000 | 0.348 |
| Alternating hourly pattern | 110 | 92 | 0.089 | 1.000 | 4.000 |

The SVG and table were generated from the declared fixture arrays using the documented arithmetic. The Python verification example checks the same values against the repository feature implementations. CI verification of this new example is pending at creation. These are engineering examples, not human-data results, sleep measurements or diagnostic evidence.

Run: `uv run --no-sync python -B -m examples.visual_gallery_check`.
