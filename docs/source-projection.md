# Candidate source-to-timestamp projection

This fabricated-fixture component accepts the provisional exact source header
timestamp,date,activity and produces a timestamp,date in-memory stream.
It reads CSV structure but discards the activity cell without interpreting,
validating or aggregating its value. Blank and nonnumeric activity values
therefore do not affect timestamp coverage. Coverage is not evidence that
activity values are usable; outcome validation belongs to a later approved
analysis. Malformed CSV or unexpected row width still fails structurally.

The complete projection is validated with the existing timestamp iterator
before it is returned. Duplicate, unordered, invalid and empty timestamps
fail without returning a partial result. Calendar gaps are preserved.
No disk writes, network access, logging or outcome calculations occur.
The projection itself remains sensitive. Memory scales with source timestamps;
large real recordings have not been benchmarked for this adapter.

    uv run --no-sync python -B -m unittest discover -s tests -p test_source_projection.py -v

The schema is provisional, not verified against the actual archive. No
human records are used or authorized. Independent source review and local
permission remain necessary. See [local readiness](local-execution-readiness.md).
