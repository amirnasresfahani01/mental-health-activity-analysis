# Local-only acquisition and archive preflight

Use the versioned [Zenodo record](https://doi.org/10.5281/zenodo.1219550) and its official file link. The published file details and access conditions are recorded in [data provenance](../data/README.md).

## Gate before acquisition

Confirm exact primary terms, version and permitted storage/processing, including any institutional ethics and data-protection requirements. Obtain data only into an approved access-restricted, encrypted local directory; no uploads to public Git, CI, chat or unapproved cloud storage. Use a reviewed private backup policy. Record source, acquisition time, byte size and independently obtained publisher digest (if available). Never infer publisher verification from a self-computed digest.

## Read-only preflight (after gate)

From the repository root, with the approved local archive available:

    uv run --no-sync python -B -m src.archive_inventory "<approved-local-archive-path>"

Optionally supply --expected-sha256 with a verified publisher SHA-256, not a guessed value. The command checks portable member paths, duplicates and case collisions, file-directory conflicts, special members, encryption, size caps and CRCs without extracting files. It reports aggregate counts and a digest only. Keep real output private until reviewed. The expected documented layout is 23 condition CSVs, 32 control CSVs and one scores CSV; inventory counts are not proof of cohort membership. The 64 MiB archive, 512 MiB expanded and 512 member caps are provisional safety defaults, not dataset specifications. Unexpected archives require review, never automatic extraction. This is not a hardened sandbox for hostile archives.

## Research contract gate

Before group outcomes are examined: reconcile identifiers with metadata, inspect actual headers/types and recording clock/DST, verify nonwear semantics, quantify missingness and recording coverage, and predefine inclusion and sensitivity analyses. The current complete-day rule is provisional. No clinical claims. Do not publish participant-level inventories, dates, scores or logs.
