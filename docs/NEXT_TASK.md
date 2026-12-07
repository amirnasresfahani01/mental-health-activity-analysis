# Current task: RL-001-2.2 — Verify data provenance and freeze the research contract

Status: **PLANNED**. The synthetic prototype is ready for integration checks. The local baseline sync (RL-001-1.7) was confirmed in the private progress record; latest Windows sync and fresh Codex Cloud restoration of subsequent changes must be verified separately.

1. Verify the primary Depresjon record, version, original file metadata and usage conditions. See data/README.md. If inaccessible, report the exact blocker; do not substitute unofficial participant data.
2. Confirm appropriate authorised storage, ethics and access requirements before acquisition. No human data or participant-level derivatives in Git, public CI, logs or unapproved cloud storage.
3. Review the actual recording schema, time zone and nonwear rules, participant identifier mapping, coverage and missingness before defining inclusion criteria. Freeze a protocol before group comparisons; the current 1,440-minute complete-day policy is provisional.
4. Re-run the synthetic baseline and document actual CI and local revision. Remeasure the refactored CSV parser if benchmarking. Do not alter the lockfile or global Python without justification.
5. Keep research findings, AI-assisted engineering work and independently demonstrated learner skills distinct. Public code/tests/docs may be developed under the maintainer's standing permission; scientific manuscripts and private or human data require separate approval.

Acceptance: verified provenance and terms, safe acquisition plan, and a documented contract or an explicit blocker. No clinical or causal conclusions.
