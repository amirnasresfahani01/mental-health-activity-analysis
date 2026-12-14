# Scientific readiness checkpoint — December 2026

This technical checkpoint closes the current documentation work package,
not the scientific gates. No human-data analysis, frozen protocol, manuscript
or publication approval is implied.

## Completed planning artifacts

| PR | Deliverable | Remaining decision |
| --- | --- | --- |
| [76](https://github.com/amirnasresfahani01/mental-health-activity-analysis/pull/76) | [Targeted literature review](literature-methods-review.md) | Independent source review and novelty assessment |
| [77](https://github.com/amirnasresfahani01/mental-health-activity-analysis/pull/77) | [Duration feasibility](recording-duration-feasibility.md) | Common-window length and support rule |
| [78](https://github.com/amirnasresfahani01/mental-health-activity-analysis/pull/78) | [Publisher metadata](publisher-metadata-review.md) | Actual archive coding and applicability |
| [79](https://github.com/amirnasresfahani01/mental-health-activity-analysis/pull/79) | [Local procedure](local-feasibility-procedure.md) | Approved local adapter and reviewer |

The latest verified baseline is PR 79, head
`83d466ee237ff58eb0243f1a4a23070691dfe1b8`, merged as
`6836e8bcc6f34e5e55472ae40d34c2b7ca831ae5`. [Locked CI run 49401245112](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/49401245112)
passed 317 tests on each OS (Ubuntu 2.730 s, Windows 6.242 s),
and all 13 historical synthetic snapshot comparisons per OS.
Maximum absolute difference was 5.551115123125783e-17 against tolerance 1e-12.
The Ubuntu OSV query returned no advisory IDs for the four locked PyPI
packages at that time. [Repository checks](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/49401245092)
also passed. These are engineering observations, not scientific validation.

## Gate status

All eight [scientific gates](local-scientific-readiness.md) remain pending.
G1 requires a documented permission decision and approved local storage.
G2–G4 require verified linkage, timestamp eligibility, metadata semantics,
common support and design diagnostics without activity outcomes.
G5 requires a dated reviewed design freeze; G6 requires validation of that
specific design; G7 requires approved local analysis; G8 requires separate
disclosure review. The historical aggregate reference remains unchanged.

## Next implementation acceptance criteria

A candidate local feasibility adapter is the next justified engineering task.
Before using human records, validate it on fabricated inputs and review it
independently. Requirements:

- Accept explicit, reviewed input schemas and reject unexpected fields,
  ambiguous codes, duplicates and unresolved linkage.
- Separate timestamp-only coverage from activity outcomes. No outcome
  summaries, model fitting or automatic covariate/window selection.
- Preserve calendar gaps and distinguish complete days from elapsed span.
- Reuse existing metadata and design checks rather than inventing new
  thresholds; require reviewed policy inputs for any scientific decision.
- Keep results and errors private by default; no network, telemetry,
  repository writes or participant identifiers in public output.
- Test malformed inputs, missing dates, mismatched linkage, and outcome
  independence using fabricated fixtures only.

This is a requirements list, not an implemented or approved adapter.
Do not claim local feasibility until actual approved evidence is reviewed.
If a design cannot be justified, omit the adjusted estimate rather than
select a model after seeing outcomes.

## Remaining boundaries

The literature review is targeted, not systematic. Direct publisher access
and exact archive codebook verification remain unresolved. No scientific
novelty, causal effect, diagnostic accuracy or clinical utility is established.
The [engineering report](final-engineering-report.md) records remaining
privacy, supply-chain and release gates. No licence, tag or publication is
authorized. Human records and private review evidence must stay outside Git.
