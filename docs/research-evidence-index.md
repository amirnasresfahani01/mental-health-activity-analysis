# Research evidence index

This index separates verified engineering demonstrations from exploratory human-data evidence. It is not a clinical validation report.

| Question | Evidence | Status |
| --- | --- | --- |
| Where did the dataset come from? | [Provenance](../data/README.md) | Artifact documented; local handling only |
| What human-data results are available? | [Aggregate report](depresjon-aggregate-report.md) | Historical exploratory comparison |
| What is the next scientific gate? | [Next task](NEXT_TASK.md) · [Feasibility protocol](covariate-feasibility-protocol.md) | Pending local outcome-blind review |
| How does feature extraction scale? | [Benchmark](verified-feature-benchmark.md) · [Scaling](verified-feature-scaling.md) | Verified synthetic workloads |
| What does the synthetic model achieve? | [Baseline](verified-synthetic-ml.md) · [Seed sensitivity](verified-seed-sensitivity.md) | Artificial vectors only |
| Is the synthetic signal distinguishable from the permutation null? | [Label permutation](verified-label-permutation.md) | p = 0.07; no claim of significance at 0.05 |
| How uncertain are the synthetic metrics? | [Conditional bootstrap](verified-participant-bootstrap.md) · [Grouped full refit](verified-refit-bootstrap.md) | Descriptive percentile spreads |
| How does synthetic input corruption affect results? | [Robustness](verified-model-robustness.md) | Fixed-model validation stress |
| How can the experiments be reproduced? | [Integrated report](comprehensive-synthetic-ml-report.md) · [Setup](../README.md#initial-setup) | Locked environment and source CI references |
| Is the project ready for human-data adjusted analysis? | [Readiness report](research-readiness-report.md) · [Local gates](local-scientific-readiness.md) | Engineering verified; human-data gates pending |
| How are small-sample diagnostics combined? | [Integrated synthetic statistical review](synthetic-statistical-review.md) | Artificial cohort; no clinical inference |
| What is the engineering release scope? | [Release candidate](engineering-release-candidate.md) | Historical verified baseline; release and scientific gates pending |
| How are locked dependencies checked? | [Dependency security](dependency-security.md) | Version-specific OSV query; not a security guarantee |
| What closes the engineering work package? | [Engineering completion report](final-engineering-report.md) | Verified candidate; open privacy and scientific gates |
| What methods are already established in the literature? | [Targeted methods review](literature-methods-review.md) | Technical planning; not a systematic review or frozen protocol |
| How should recording-duration bias be assessed? | [Duration feasibility supplement](recording-duration-feasibility.md) | Draft; common-window length and local evidence pending |
| What does the publisher metadata describe? | [Publisher metadata review](publisher-metadata-review.md) | Published semantics; local coding and applicability pending |
| How is local feasibility organized? | [Local feasibility procedure](local-feasibility-procedure.md) | Draft operational sequence; no gates certified |
| What is the current scientific handoff? | [Scientific readiness checkpoint](scientific-readiness-checkpoint.md) | Planning complete; all eight human-data gates pending |
| Has the candidate feasibility chain been tested? | [Verified fabricated scenarios](local-execution-readiness.md) | Seven scenarios; no local human-data authorization |
| Has the full ZIP-to-feasibility chain been verified? | [Archive pipeline readiness](archive-pipeline-readiness.md) | Two fabricated scenarios; all scientific gates pending |
| Is there an interactive demonstration? | [Dashboard guide](dashboard.md) · [Metrics](verified-dashboard-benchmark.json) | Synthetic fixtures only; local or Docker |
| Where are figures collected? | [Visual gallery](visual-gallery.md) | Reviewed technical artifacts |

Human recordings, participant-level derivatives and private audit logs must remain in approved local storage. Do not treat successful CI or synthetic experiments as evidence of clinical utility. Independent scientific review, adjusted analysis and external validation remain pending.
