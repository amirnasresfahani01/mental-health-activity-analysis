# Integrated synthetic feasibility demonstration

Seven fabricated scenarios exercise the linked timestamp and metadata adapter.
Each uses 16 invented recordings, eight per cohort, with two invented age
and gender categories. No actual dataset, clinical labels or outcomes are
loaded. The two-day window and support thresholds are test parameters only.

| Scenario | Expected check |
| --- | --- |
| Balanced | Full rank, four shared strata, 12 residual degrees of freedom |
| Missing metadata | Insufficient complete cases |
| No overlap | No shared joint strata |
| Sparse | Four shared strata fail the stricter support rule |
| Rank deficient | Perfectly dependent age and gender indicators |
| Calendar gap | Primary screening unchanged; strict window ineligible |
| Missing cohort | No eligible condition recordings; design not evaluated |

The regression tests assert these expectations, reversed input order parity,
and absence of fabricated identifiers in the aggregate output. All outputs
are marked private and publication_authorized is false even in these fixtures.
The demo wrapper labels the entire result fabricated. These engineering
expectations do not establish clinical validity or local scientific readiness.

    uv run --no-sync python -B -m examples.synthetic_linked_feasibility
    uv run --no-sync python -B -m unittest discover -s tests -p test_synthetic_linked_feasibility.py -v

The locked workflow runs the fabricated demonstration on both operating
systems. Actual observed CI evidence must be reviewed separately.
See [linked feasibility](linked-feasibility.md).
