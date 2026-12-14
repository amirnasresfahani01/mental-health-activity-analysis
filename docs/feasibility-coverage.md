# Timestamp-only coverage feasibility

The candidate component consumes the strict [timestamp projection](feasibility-input.md)
to exhaustion before returning private coverage counts. It distinguishes observed
minutes, inclusive calendar span, observed and absent dates, complete dates,
partial boundary dates and relaxed eligible dates.

Historical candidate rules remain unchanged: 1,440 unique minutes for complete
dates; at least 1,296 minutes for relaxed interior dates; at least seven complete
dates for duration eligibility. Complete boundary dates remain eligible. A
single partial observed date counts as one partial boundary, not two.

The caller must supply a positive integer window length. The first complete
date anchors the strict calendar window. A gap or partial date within it
makes the window ineligible; later dates cannot substitute for missing dates.
No calendar expansion, activity aggregation, imputation, file writes or network
access occurs. Counts refer to naive device timestamps, not verified wear time
or DST-adjusted days. Outputs remain private, even without identifiers.

Synthetic test command:

    uv run --no-sync python -B -m unittest discover -s tests -p test_feasibility_coverage.py -v

The window length and local clock interpretation remain undecided. See the
[duration protocol](recording-duration-feasibility.md). No human-data use or
scientific gate is approved by this implementation.
