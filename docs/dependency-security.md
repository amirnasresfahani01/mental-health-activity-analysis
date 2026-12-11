# Locked dependency advisory audit

Run `uv run --no-sync python -B -m examples.audit_locked_dependencies` from the repository root. The standard-library client submits only external PyPI package names and exact versions from `uv.lock` to the [OSV batch API](https://google.github.io/osv.dev/post-v1-querybatch/). It reports matching advisory IDs and exits nonzero for findings or incomplete responses. CI runs the live query once on Ubuntu; unit tests use fabricated responses without network access.

An empty result means no matching advisory was returned at query time, not that dependencies are safe. This does not cover CPython, uv, GitHub Actions, bundled native libraries, unpublished vulnerabilities, or historical repository content. No participant data, repository metadata, or credentials are submitted. No additional package is installed.
