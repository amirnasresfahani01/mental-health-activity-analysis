# Candidate outcome-blind input boundary

This component accepts an explicit timestamp-only CSV projection with exact
header timestamp,date, and metadata mappings containing only number and
explicit policy fields. It rejects extra outcome columns, malformed dates,
non-minute timestamps, duplicate or unordered observations, empty recordings,
noncanonical metadata strings, unknown codes and unresolved metadata linkage.
The existing metadata audit supplies private marginal counts.

The timestamp iterator must be exhausted before accepting a result. Calendar
gaps are retained; no timezone conversion or wear inference is performed.
The projection must be prepared and independently reviewed in approved local
storage; this component does not extract a projection from raw recordings.
It has no file-writing, network, logging or model-fitting interface. Returned
metadata summaries remain private. It does not certify permissions, scientific
coding, coverage eligibility or a design. No human-data execution is authorized.

Synthetic checks:

    uv run --no-sync python -B -m unittest discover -s tests -p test_feasibility_input.py -v

See [scientific readiness checkpoint](scientific-readiness-checkpoint.md).
