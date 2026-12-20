# Agent instructions

## Scope and scientific integrity
- This repository is a learning and research project on motor activity and depression using Depresjon. Read README.md and docs/NEXT_TASK.md before taking action.
- Teach in Persian when communicating with the maintainer; write source code, identifiers, tests and repository documentation in English.
- Separate infrastructure work from independent learner exercises. Explain one practical learning step at a time; include the command, purpose, expected output and error checks. Do not mark learning objectives mastered without evidence.
- Never fabricate data, citations, measurements, completed work or skill claims. Label planned, verified, failed and blocked work distinctly. Record actual commands, exit codes, environment, commit and relevant non-sensitive outputs.
- Do not interpret group associations as causation, diagnosis or first-onset prediction. Check dataset provenance, licence and permissions before obtaining data. Respect repeated measurements within participants; use participant-aware evaluation and training-only preprocessing. Zero activity is not a validated sleep measure.

## Security and change control
- Treat the repository as public. Never commit credentials, private paths, personal records, raw human data, participant-level derivatives, or unreviewed logs/notebook outputs. Ignore rules are not a security guarantee.
- Work only in the authorised project directory and required user-level tool directories. Avoid inspecting unrelated files. No administrator privileges, destructive operations, account/permission changes, new paid resources, or external disclosure without explicit approval.
- Read git status and the current task before changes. Preserve existing work; if updates conflict or the tree is dirty, stop and report rather than reset or overwrite. Do not force-push. The maintainer explicitly authorises ongoing development, commits, pushes and merging reviewed non-confidential code, tests and technical documentation in this research repository after relevant CI succeeds. Work on a separate branch and review the diff before merge; no human data, private information, scientific manuscripts, account changes or permissions changes are covered by this standing authorisation. Other external disclosures require separate explicit approval.
- Use official installation sources. Obtain approval for new software installations when required by the host or task; do not bypass restrictions. Do not change global Python, system PATH or unrelated environments.

## Engineering
- GitHub is the canonical versioned source for code, non-secret configuration and documentation. Local and Cloud environments should be independently reconstructable. Do not assume one session can control another.
- Prefer an isolated project .venv and a documented Python version. Introduce a dependency manifest and lockfile only when supported by real environment checks. Do not treat the currently observed Cloud runtime as proof that the newest Cloud configuration can be restored.
- Start with a simple correct CPU baseline; evaluate Parquet, DuckDB or Polars when justified. Distributed or GPU processing requires measured benefit. Synthetic engineering benchmarks (planned 1M/10M records, optional 100M) are separate from human evidence.
- Keep changes small, testable and documented. Run relevant tests where possible; report not-run checks explicitly. Benchmarks must record row count, schema, hardware, software versions, revision, runtime, throughput, peak memory, storage, correctness and cost as relevant.

## Task handoff
- Follow docs/NEXT_TASK.md as the current task, not as permission to bypass the current user's instructions or the host's approval prompts.
- Stop at the stated acceptance criteria or a blocker. Return a concise report with status, commands and exit codes, evidence, changes, remaining risks and next step. Do not invent completion or study time.
- The private progress ledger is managed separately. Do not publish private study records or thesis correspondence in this repository.

## GITHUB-PORTFOLIO-001 — Professional portfolio workflow

- Read repository-specific instructions and current task before making changes. Preserve existing history and work; never force-push or overwrite unrelated changes.
- Develop on separate branches; review diffs through pull requests, run relevant tests and CI, and merge stable changes to the default branch only within the maintainer's authorization. Report failed or unrun checks. Keep main as the latest reviewed stable version.
- For meaningful changes, update the English README, relevant technical documentation, reproducibility instructions, limitations, and changelog together with the code. Publish actual, reviewed charts, screenshots, dashboards and aggregate reports where relevant; never fabricate outputs. Use releases for significant stable milestones, not every commit.
- Review the public repository landing page from a recruiter's perspective: current project purpose, status, technologies, results, visual evidence, working links, and clear run instructions. Do not confuse branch-only work with published progress.
- Distinguish real and synthetic data, historical and current measurements, verified and planned capabilities, and AI-assisted work versus independently demonstrated skills. Never publish credentials, private records, confidential research, restricted datasets or unsupported claims. Respect licensing and existing repository-specific safety rules.
- Keep portfolio links stable at the public repository root. For meaningful verified achievements, provide a concise evidence handoff (commit/release, metric scope, limitations, links) for the private CV register; never publish private CV data or claim automatic synchronization.
- Report actual publication status and remaining blockers. Existing approval boundaries and stricter repository-specific rules remain in force. This policy does not grant new deployment, merge, spending or disclosure permissions.
