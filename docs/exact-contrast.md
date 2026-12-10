# Exact two-sample permutation reference — synthetic only

This numerical reference enumerates all index partitions of a fixed pooled
sample into the original group sizes. Each person contributes one finite,
nonnegative activity mean and must have a unique canonical identifier.
Repeated values remain distinct observations. The signed difference is A
minus B; the two-sided statistic is its absolute magnitude. The p-value is
the fraction of partitions at least as extreme as observed, including the
original assignment. It uses exact rational comparisons of represented
floating-point values to avoid tie errors. This convention can differ from
twice the smaller one-sided tail for asymmetric null distributions.

## Hand-checkable artificial example

For fabricated values A = (0, 1), B = (2, 3), the observed difference is -2.
There are six index partitions, with differences -2, -1, 0, 0, 1, 2.
Two are at least as extreme in absolute magnitude, giving 2/6 = 1/3.
No diagnostic labels or human observations are used.

## Scope and safeguards

Exact enumeration is conditional on the exchangeability of independent
participant observations under the null (e.g. identical distributions).
It is not generally an exact test of equal means with unequal distributions
or variances. It does not remove confounding, justify diagnosis comparisons,
establish a causal effect, or yield a confidence interval. A small sample
can have coarse p-value resolution and low power. No null or significance
threshold is selected for Depresjon. The reference refuses more than 24
participants or more than 100,000 partitions; a lower cap is configurable.
No automatic Monte Carlo fallback, pooling, or alternative contrast.

The module has no real-data entry point. Before any human analysis, review
the diagnosis coding, eligibility, estimand, exchangeability assumptions,
uncertainty approach, multiplicity and disclosure rules, then freeze a plan
in approved private storage. An exact computation is not a guarantee of
scientific validity. This does not replace the bootstrap interval guard.

Run the synthetic tests:

    uv run --no-sync python -B -m unittest discover -s tests -p test_exact_contrast.py -v

## Method reference

- SciPy permutation-test documentation (independent samples, exact partitions,
  alternative conventions): https://docs.scipy.org/doc/scipy-1.13.0/reference/generated/scipy.stats.permutation_test.html
- Chung and Romano, Exact and asymptotically robust permutation tests (2013):
  https://arxiv.org/abs/1304.5939

No SciPy dependency is introduced.
