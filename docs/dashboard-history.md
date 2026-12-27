# Dashboard development history

The dashboard was built in phases outside this repository and then reconciled with the `feat/research-dashboard` branch in December 2026.

| Phase | Scope |
| --- | --- |
| 1 | Synthetic wearable cohort, scheduled coverage, activity timeline |
| 2 | Temporal features with parity against the reference extractor |
| 3 | Participant contrasts, Hedges' g, bootstrap intervals |
| 4 | Coverage sweep, leave-one-out influence, outlier stress |
| 5 | Synthetic model benchmark with participant-level folds |
| 6 | Bootstrap of fixed predictions; first Docker and CI drafts |
| 7–8 | Data card, model card, architecture, readiness checks |
| Integration | Full test runs, locked dependencies, redesigned app, container, current documentation |

## Problems resolved during integration

- **Failing CI.** Two test modules imported scikit-learn, which was not in the lockfile. The dashboard packages are now a separate locked group. Tests that need it are skipped in the core jobs and run in a dedicated workflow, which fails if a package is missing.
- **Missing upstream modules.** The phase 8 package had three import errors because it was not a full checkout. In the repository, the modules load and the feature parity test passes.
- **Unverified runtime.** The app, all its filters and the container had never been run. They are now covered by tests.
- **Unpinned draft infrastructure.** The draft `requirements-dashboard.txt`, Dockerfile and workflow used versions that were not fully locked. The current versions use `uv.lock`, a base image digest and pinned actions.

The phase 5 and 6 metrics reproduced on the newer locked versions of scikit-learn and NumPy. The offline readiness script from phase 8 was not carried over because the locked environment and tests replace it.
