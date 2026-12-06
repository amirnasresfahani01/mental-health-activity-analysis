# Current task: RL-001-1.7 — Synchronize the verified baseline locally

Status: **PLANNED**. Run in the authorised Windows Work or Codex Local workspace, not a Linux Cloud session.

## Prior evidence

- RL-001-1.6 local offline locked sync and smoke tests were confirmed by the execution report and private progress ledger.
- The initial lockfile was independently verified on GitHub. Its SHA-256 is `c11edcdb09eb3982b1e87adc10fd9472bea0a026566e1a9bf711ac45507d3f3c`.
- PR #1 was merged as `88929ba0b89970330c68a1cffeb0644019605d03`. Before merging, fresh cache-free restores on Windows 2025 and Ubuntu 24.04 passed, including exact lockfile-byte verification (Actions run 47710054207).
- A fresh restore of the latest Codex Cloud environment configuration remains a separate unverified task.

## Task

1. Confirm this is the authorised Windows repository. Read AGENTS.md. Inspect current branch, HEAD, origin and working-tree status. Do not discard any local changes.
2. The previously untracked uv.lock may still exist locally. If so, hash it and compare it with the verified remote file. If it differs, stop. Even if identical, preserve it and stop for a safe reconciliation plan if Git would overwrite it; never force checkout, reset or clean. If any other unexpected change exists, stop and report.
3. When safe and with approved network access, fetch and fast-forward the local main to the current origin/main. If an untracked lockfile obstructs the fast-forward, report the blocker; do not remove or move it without approval.
4. Verify uv.lock SHA-256, Git status, existing isolated Python 3.12.14 and workspace-local uv. Run the existing regression tests and dependency consistency check using the existing environment. Do not install or remove packages or modify PATH for this task.
5. Report commands, exit codes, actual versions, revision, lockfile hash, tests and remaining blockers. Update only the private progress record supported by the evidence, if authorised.

## Acceptance criteria

Local main is safely synchronized, the committed lockfile matches the verified SHA-256, the existing virtual environment remains intact, and the checks pass. If any condition is blocked, report partial progress accurately.

Do not download participant data, commit/push new changes, modify the Cloud configuration, or claim scientific results. The next educational stage is a beginner-level independent Python/Pandas exercise, not further infrastructure expansion.
