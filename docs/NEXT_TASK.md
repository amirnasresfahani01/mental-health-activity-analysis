# Current task: RL-001-1.6 — Initial dependency lock and local smoke test

Status: **PLANNED**. Run in the Windows local execution session, not a Cloud session.

## Prior evidence

The maintainer's Codex Local report confirmed completion of RL-001-1.5.8 at commit 5ba364db804a6f2116363563415ced524e5c1b24: CPython 3.12.14 x64 in an isolated .venv, uv 0.13.13 installed from the official release, original system Python preserved, .venv ignored, and two Git ignore tests passed. These are reported local execution results, not independently executed by the command center. A fresh restore of the latest Cloud configuration remains unverified.

## Task

1. Confirm this is the authorised Windows checkout. Check git status and origin; if clean, update with git pull --ff-only origin main. Stop if unexpected changes or conflicts exist. Read AGENTS.md, .python-version and pyproject.toml.
2. Locate the previously installed workspace-local uv executable (PATH was deliberately not changed). Verify its version and the existing .venv interpreter using direct paths. Confirm CPython 3.12.14 and isolation. Do not recreate the environment or change system PATH. Stop on mismatch.
3. With required installation approval, resolve the declared dependencies from the official PyPI index using the existing uv executable and interpreter: uv lock. Use the existing managed interpreter; do not download another Python. Inspect uv.lock for unexpected sources, credentials or private paths. Do not silently substitute packages or versions on errors.
4. Install the resolved dependencies into the existing project .venv using uv sync --locked --no-python-downloads --python <existing .venv interpreter path>. Do not modify global Python or other environments. Verify interpreter version again. If uv proposes replacing the environment, stop and report before proceeding.
5. Check the lock using uv lock --check and dependency consistency using uv pip check --python <existing .venv interpreter path>. Record actual installed NumPy and pandas versions.
6. Using the .venv interpreter, run a synthetic in-memory smoke test: import numpy and pandas, build a DataFrame with activity values [1, 2, 3], assert that its mean is 2.0 and numpy.sum([1, 2, 3]) equals 6. Run python -B -m unittest discover -s tests -v with the same interpreter. No real data.
7. Report exit codes, actual versions, lockfile SHA-256, test outcomes, git status and blockers. Expected tracked change is the newly generated uv.lock only; inspect before publication. Leave it uncommitted unless the maintainer explicitly authorises a commit and push. If authorised, push only the reviewed lockfile to a dedicated branch for review, not directly to main. Do not copy the full lockfile into chat unless requested.

## Acceptance criteria

- Existing isolated Python 3.12.14 and default Python preserved.
- Lock resolution and locked sync succeeded; lock check and dependency consistency passed.
- Both synthetic assertions and existing regression tests passed.
- Lockfile generated from real resolution; no invented package versions or results.
- Report SUCCESS for local execution only when checks pass. Cross-platform reproducibility, remote publication of the lockfile and latest Cloud restore remain separate checks.

## Scope limits

Only NumPy and pandas are direct dependencies at this stage. No JupyterLab, GPU framework, real data download, scientific claims or large-scale benchmarks. Introduce additional tools when required by the next learning stage.
