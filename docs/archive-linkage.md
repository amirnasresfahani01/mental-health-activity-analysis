# Candidate archive linkage

This component checks an explicit provisional ZIP layout, using only
fabricated fixtures. The caller specifies an empty root or one exact portable
root directory. The only permitted files are scores.csv and one CSV per
identifier under condition/ or control/. Directory entries are optional.
Unexpected members are rejected, not silently ignored.

Existing archive path/type validation is reused. Case collisions, duplicate
identifiers (including across cohorts), missing metadata and absent cohorts
fail. Member count and declared expanded-size limits are checked. Identifier
case is preserved for metadata linkage, while case-folded duplicates fail.
Returned member references and identifiers remain private.

This is a central-directory check only: it does not read member contents,
verify CRCs, verify compressed archive size, establish publisher provenance,
or reconcile metadata rows. The existing bounded archive inventory and
strict metadata projection are distinct required checks. No extraction,
filesystem writes, logging or outcome calculations are performed.

    uv run --no-sync python -B -m unittest discover -s tests -p test_archive_linkage.py -v

The exact real archive layout and permitted metadata schema are unverified.
This candidate does not authorize human-data processing. See
[local readiness](local-execution-readiness.md).
