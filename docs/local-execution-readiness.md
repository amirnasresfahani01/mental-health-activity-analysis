# Local execution readiness — verified fabricated evidence

The candidate in-memory feasibility chain was implemented in PRs 81–84.
This closes the fabricated engineering work package, not local scientific
authorization. No human records were used in these experiments.

## Verified CI evidence

PR 84 head `15ce486abcb87db24e0774036c15ac129908dfae`, [locked run 49423447937](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/49423447937)
and [repository checks](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/49423447915)
passed. Windows job 152129547961 ran 340 tests in 9.818 seconds;
Ubuntu job 152129548409 ran 340 tests in 3.303 seconds. Both reported OK.
All 13 historical synthetic snapshot comparisons per OS passed.
The seven new scenario JSON outputs were identical after parsing.
The [snapshot](verified-linked-feasibility.json) preserves both parsed outputs.

![Verified fabricated scenario screening](assets/verified-linked-feasibility.svg)

| Scenario | Complete cases (condition/control) | Rank | Primary screen | Strict window eligible |
| --- | --- | --- | --- | --- |
| Balanced | 8/8 | 4/4 | Pass | 16/16 |
| Calendar gap | 8/8 | 4/4 | Pass | 0/16 |
| Missing cohort | Not evaluated | — | Blocked | 8/16 |
| Missing metadata | 4/8 | 4/4 | Blocked | 16/16 |
| No overlap | 8/8 | 3/4 | Blocked | 16/16 |
| Rank deficient | 8/8 | 3/4 | Blocked | 16/16 |
| Sparse strata | 8/8 | 4/4 | Blocked | 16/16 |

The calendar-gap scenario passes the primary design screen despite having no
strict-window-eligible recordings. The sparse scenario fails the explicit
joint-cell threshold despite full rank. Neither behavior establishes human
sample adequacy. All scenarios set publication_authorized to false.

## Reproduction (fabricated inputs only)

    uv run --no-sync python -B -m examples.synthetic_linked_feasibility
    uv run --no-sync python -B -m unittest discover -s tests -p test_verified_linked_feasibility.py -v

## Remaining local requirements

The [linked adapter](linked-feasibility.md) accepts reviewed timestamp-only
streams and canonical metadata mappings. It does not prepare those projections
from the actual archive or verify original cohort membership independently.
Before any local human-data use, obtain G1 authorization, verify source schema,
review a local projection procedure, confirm clock conventions, resolve
metadata coding, and choose justified policies without examining outcomes.
All eight [scientific gates](local-scientific-readiness.md) remain pending.
No adjusted estimates, clinical claims, manuscript or release are approved.
