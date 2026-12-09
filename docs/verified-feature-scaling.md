# Verified synthetic feature scaling

Measured in the same Ubuntu 24.04 job on 9 December 2026 UTC: [CI run](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48198965027/job/147946000722). Both workloads used Python 3.12.14, NumPy 2.5.5 and four logical CPUs. All 152 tests passed. The [JSON snapshot](verified-feature-scaling.json) preserves the actual measurements.

| Rows | Reference median (s) | Single-pass median (s) | Speedup | Single-pass rows/s | Reference traced peak (B) | Single-pass traced peak (B) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 43200 | 0.353044 | 0.067545 | 5.227 | 639575 | 89744 | 90736 |
| 259200 | 2.257429 | 0.427135 | 5.285 | 606834 | 504773 | 505856 |

Sixfold input growth yielded 6.32x single-pass median time and 6.39x reference median time. Exact 15-field parity held at both sizes. Two workload sizes do not establish asymptotic complexity. The larger recording is a synthetic engineering stress fixture, not a representative human recording. Memory is traced allocation peak, not total RSS; cost is unmeasured. See [method](feature_benchmark.md).
