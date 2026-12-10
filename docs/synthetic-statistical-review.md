# Integrated statistical review — synthetic only

A fixed example integrates the diagnosis feasibility screen, exact
permutation reference, leave-one-participant-out sensitivity and Holm
adjustment. All six condition members and one control record are invented.
Codes X, Y and P have no clinical meaning. The three-feature family is fixed
in the example; it is not a proposed human-data hypothesis family.

The screening example passes a minimum of three people per target and
blocks a minimum of four. These are engineering test thresholds, not
scientifically justified sample sizes. The blocked scenario is reported
only as a screen; no statistics are calculated for it. Each feature in the
passing example has 20 index partitions.

![Synthetic contrast sensitivity and multiplicity](assets/synthetic-statistical-review.svg)

| Fabricated feature | Full difference | Deletion range | Sign reversals | Exact p | Holm p |
| --- | ---: | --- | ---: | ---: | ---: |
| Influential point | 1 | -2 to 2.5 | 1 | 1.00 | 1.00 |
| Separated groups | -6 | -6.5 to -5.5 | 0 | 0.10 | 0.30 |
| Constant feature | 0 | 0 to 0 | 0 | 1.00 | 1.00 |

The table is a hand-checkable expected result verified by regression tests.
The figure is generated from the actual integrated example and its
committed content is compared byte-for-text in CI. The deletion range is
not an interval estimate. Exact permutation validity requires exchangeability
under the null, and Holm adjustment requires valid marginal p-values.
Even complete separation here yields a two-sided p-value of 0.10 before
adjustment. No significance decision, power calculation, clinical effect,
or human-data feasibility result follows.

## Reproduce

From the repository root in the locked environment:

    uv run --no-sync python -B -m examples.synthetic_statistical_review
    uv run --no-sync python -B -m examples.synthetic_statistical_review --check
    uv run --no-sync python -B -m unittest discover -s tests -p test_synthetic_statistical_review.py -v

See [diagnosis feasibility](diagnosis-feasibility.md), [exact contrast](exact-contrast.md)
and [sensitivity and multiplicity](contrast-sensitivity.md). The actual
human-data plan and codebook remain unresolved. Do not copy private data
or reports to the public repository.
