# Archive pipeline readiness — verified engineering handoff

The candidate archive-to-feasibility chain is now verified on invented
fixtures. This is the end of the planned source-adapter engineering package,
not approval for human-data analysis or publication.

## Verified baseline

PR 89 head `4f7a55adb475ed76524df0e4f30a7fb74fab41b5`
passed [repository checks](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/49431587765)
and [locked restore](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/49431587716).
Ubuntu job 152157832542: 363 tests in 8.379 seconds, OK.
Windows job 152157832139: 363 tests in 8.737 seconds, OK.
All 26 historical snapshot comparisons passed (13 per OS), maximum
absolute difference 5.551115123125783e-17 at tolerance 1e-12.
The [archive snapshot](verified-archive-feasibility.json) preserves both
parsed demonstration outputs, identical across operating systems.

| Fabricated scenario | Primary eligible | Strict two-day window | Rank | Residual df | Primary screen |
| --- | ---: | ---: | ---: | ---: | --- |
| Balanced | 16/16 | 16/16 | 4/4 | 12 | Pass |
| Calendar gap | 16/16 | 0/16 | 4/4 | 12 | Pass |

Each scenario has 46,080 invented minute rows and eight recordings per
cohort. Neither scenario has seven-day-eligible recordings. The strict
window is a separate sensitivity criterion, not the primary screen.
Neither result authorizes publication or selects a real-data window.

PRs 86–89 added 21 regression tests. PR 88 initially failed one Windows
test because ZIP fixture construction normalized a malformed path.
The serialized fixture was corrected without relaxing the validator;
[rerun 49428025501](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/49428025501)
passed 357 tests per OS.

## Local engineering reproduction (invented data only)

Inspect a clean checkout and its revision first. Preserve local changes.
Follow the [locked setup](../README.md#initial-setup) using CPython 3.12.16
and uv 0.13.13 if the approved environment already supports them.

    git status --short
    git rev-parse HEAD
    uv run --no-sync python -B -m unittest discover -s tests -v
    uv run --no-sync python -B -m examples.synthetic_archive_feasibility
    git diff --exit-code

Expected: tests exit zero, two fabricated scenario results as above,
publication_authorized false, and no tracked-file modifications.
A failing check or unexpected result blocks further use. Local execution
on the maintainer's machine has not been verified by this CI evidence.

## Scientific handoff

All eight [local scientific gates](local-scientific-readiness.md) remain
pending. The next action is G1: verify terms, archive provenance, approved
storage, authorization and independent reviewer. Only after G1 and
appropriate review may authorized local outcome-blind checks proceed.
G2–G4 establish linkage, actual coding/comparability and design support;
G5 freezes the reviewed plan; G6 validates the chosen design on fabricated
fixtures; G7 is approved private execution; G8 requires separate disclosure
review. Do not select thresholds after examining outcomes.

The archive layout and codebook remain provisional. No human records
were processed in this package. Memory usage at real workload scale,
hostile archive resilience, actual clock conventions and local access
controls are not certified. The adapter is not a clinical tool. No new
adjusted effects, diagnosis claims, manuscript or software release follow.
Further engineering should address a demonstrated blocker rather than
increase PR or test counts for their own sake.
