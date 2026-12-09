# Verified synthetic feature benchmark

Measured on GitHub-hosted Ubuntu 24.04 and Windows 2025 on 9 December 2026 UTC. See [CI run](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48196404447) and [recorded JSON](verified-feature-benchmark.json).

| Runner | Reference median (s) | Single-pass median (s) | Speedup | Reference rows/s | Single-pass rows/s | Reference traced peak (B) | Single-pass traced peak (B) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Linux | 0.478368 | 0.091684 | 5.218 | 90307 | 471183 | 89744 | 90736 |
| Windows | 0.623466 | 0.133671 | 4.664 | 69290 | 323181 | 93880 | 94872 |

Both jobs processed the same synthetic 43,200-row CSV (1,489,500 bytes; SHA-256 `4b3f49bbd9a0786c1c2afdd90df0bef5695d91945ed6ec19de8bb0364674d205`) with exact feature parity. Both ran all 151 tests successfully. The tested checkout revision is `c081f4bb8ca662e34fbb9349de944e1628bf6582` (PR merge checkout). Python 3.12.14, NumPy 2.5.5, four logical CPUs. Three timed repeats per method after warmup. Traced Python peak increased by 992 bytes on each runner. This does not measure total process RSS. Different runners are not a controlled operating-system comparison. Cost was not measured. No human recordings were used. See [method](feature_benchmark.md).

## Performance dashboard

![Measured synthetic feature performance](assets/verified-feature-performance.svg)

Regenerate from the reviewed snapshot with `python -B -m examples.generate_feature_performance`, or verify with `--check`. This does not rerun the benchmark.
