# Release quality gate — engineering prototype

The tracked-path guard checks the Git index, including files already tracked
despite ignore rules. It rejects unexpected locations and extensions, symlinks,
submodules and unresolved index stages. It prints counts, not rejected paths.
The allowlist is intentionally narrow; a new artifact type requires review.
It is not a content scanner, secret scanner, historical audit or privacy proof.
A permitted JSON, image or source file can still contain sensitive information.

Run from the repository root:

    python -B -m src.repository_guard
    uv run --no-sync python -B -m unittest discover -s tests -v
    uv run --no-sync python -B -m examples.audit_synthetic_reproduction
    uv run --no-sync python -B -m src.synthetic_adjustment

The repository checks workflow runs the path guard. Existing read-only
workflow permissions, pinned actions and nonpersistent checkout credentials
are unchanged. Before a stable engineering milestone, review the exact-head
CI, public artifact contents, provenance, documentation and known limitations.
No human-data approval, software licence selection, or clinical validation
follows from this check. A full history and dependency vulnerability audit
remain separate tasks.
