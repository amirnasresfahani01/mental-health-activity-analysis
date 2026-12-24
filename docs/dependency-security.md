# Locked dependency advisory audit

Run `uv run --no-sync python -B -m examples.audit_locked_dependencies` from the repository root. The standard-library client submits only external PyPI package names and exact versions from `uv.lock` to the [OSV batch API](https://google.github.io/osv.dev/post-v1-querybatch/). It reports matching advisory IDs and exits nonzero for findings or incomplete responses. CI runs the live query once on Ubuntu; unit tests use fabricated responses without network access.

An empty result means no matching advisory was returned at query time, not that dependencies are safe. This does not cover CPython, uv, GitHub Actions, bundled native libraries, unpublished vulnerabilities, or historical repository content. No participant data, repository metadata, or credentials are submitted. No additional package is installed.

## Open advisory in the dashboard group

The optional dashboard group adds 42 packages to `uv.lock`. On 24 December 2026, PyPI's advisory feed listed one match: [GHSA-rr9w-vmjp-9cg9](https://osv.dev/vulnerability/GHSA-rr9w-vmjp-9cg9) (CVE-2026-137940) in Pillow 13.0.0. It is a crash in `ImageMath` integer division on crafted images. Pillow 13.0.0 is the newest release, no fixed version is listed, and Streamlit and Matplotlib both require Pillow.

The dashboard does not accept images and its code does not call `ImageMath`. The audit has no exception for this advisory, so it is expected to fail until a fix is released or the maintainer accepts the finding.
