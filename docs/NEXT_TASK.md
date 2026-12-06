# Current task: RL-001-1.5.8 — Isolated local Python environment

Status: **PLANNED**. This task is for the Windows local execution session, not a Cloud session.

## Evidence available before execution

- The local repository was cloned and matched the remote revision b4baf64c1ab28a8dd7a651d48e3255a4add74935 at the time of inspection.
- Local diagnostics reported CPython 3.15.2 and no project virtual environment. Python 3.12 was not found in the checked locations.
- A running older Cloud instance reported Python 3.12.14 and uv 0.13.9. A fresh restore of the latest published Cloud configuration has not been verified.
- No scientific packages or dependency declaration have been verified in the local project. No research data or benchmark results are available.

## Task

1. Confirm this is the local Windows checkout; read AGENTS.md. Check git status, current revision and remote. If the task file is stale or local changes conflict, stop and report. Never discard work.
2. Check uv availability and version. If absent, identify an official Astral user-level installation method and request approval before installing. Do not execute downloads from unofficial sources or bypass security prompts.
3. Check whether an exact managed CPython 3.12.14 Windows x64 build is available through uv. If unavailable, report the actual supported alternatives and stop. Do not silently substitute a version.
4. With required installation approval, install only the selected managed interpreter. Preserve existing Python 3.15.2 and global defaults.
5. If there is no existing .venv, create one within the project using the exact selected interpreter (for example, uv venv --python 3.12.14 .venv after availability is confirmed). Do not overwrite any existing environment.
6. Invoke the venv interpreter directly, report its version, architecture, sys.executable, sys.prefix and sys.base_prefix. Confirm isolation and check that the original interpreter still reports its original version. Confirm .venv is ignored using git check-ignore .venv/.
7. Report git status and actual commands, outputs and exit codes. Omit private paths and secrets from any public artifacts. A private session report may identify the project folder for troubleshooting.

## Acceptance criteria

- Exact selected version is verified inside the isolated virtual environment.
- Existing Python is preserved and .venv is ignored.
- No unrelated files or system settings are changed; no scientific dependencies are installed and no commits or pushes are made by this task.
- Report SUCCESS only if all required checks pass; otherwise report BLOCKED or PARTIAL with the reason and proposed next action.

## Not in scope

Cloud restore verification, dependency locking, research data download, scientific analysis, GPU setup, CI and benchmarks. These are separate future tasks. The suggested version is conditional on availability and subsequent Cloud compatibility checks. A successful local setup is not proof of cross-platform reproducibility.
