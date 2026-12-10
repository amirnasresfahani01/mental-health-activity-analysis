"""Synthetic-only exact absolute-mean-difference permutation reference.

No human-data loader, diagnostic labels, eligibility decision, or disclosure
approval. Exchangeability is an external assumption, not a software check.
"""
from collections.abc import Iterable
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from math import comb, isfinite
from numbers import Real


@dataclass(frozen=True, slots=True)
class ExactContrast:
    n_a: int
    n_b: int
    mean_difference: float
    partitions: int
    exceedances: int
    p_value: float


def _values(records, seen):
    result = []
    for identifier, value in records:
        if not isinstance(identifier, str) or not identifier or identifier != identifier.strip():
            raise ValueError("Expected canonical participant identifier")
        if identifier in seen:
            raise ValueError("Repeated participant identifier")
        seen.add(identifier)
        if isinstance(value, bool) or not isinstance(value, Real):
            raise ValueError("Expected finite nonnegative activity mean")
        try:
            number = float(value)
        except (OverflowError, ValueError):
            raise ValueError("Activity mean outside finite float range") from None
        if not isfinite(number) or number < 0:
            raise ValueError("Expected finite nonnegative activity mean")
        # Preserve the exact represented float; comparisons of ties are exact.
        result.append(Fraction.from_float(number))
        if len(result) > 24:
            raise ValueError("Synthetic reference supports at most 24 participants")
    return result


def exact_mean_contrast(
    group_a: Iterable[tuple[str, float]],
    group_b: Iterable[tuple[str, float]],
    *, max_partitions: int = 100000,
) -> ExactContrast:
    """Enumerate index partitions, not distinct values or row permutations.

    Absolute two-sided statistic; direction A minus B. Valid under a
    distributional exchangeability null, not merely equality of means under
    unequal distributions. No interval or clinical inference is produced.
    A computational cap fails closed rather than changing the test silently.
    """
    if type(max_partitions) is not int or not 1 <= max_partitions <= 100000:
        raise ValueError("Expected partition cap from 1 to 100000")
    seen = set()
    a, b = _values(group_a, seen), _values(group_b, seen)
    n_a, n_b = len(a), len(b)
    n = n_a + n_b
    if min(n_a, n_b) < 2 or n > 24:
        raise ValueError("Require at least two per group and at most 24 in total")
    partitions = comb(n, n_a)
    if partitions > max_partitions:
        raise ValueError("Exact partition budget exceeded")
    pooled = a + b
    total = sum(pooled)
    # Compare integer-scaled differences using exact rational arithmetic.
    # D = (n * sum(A) - n_a * total) / (n_a * n_b).
    observed = n * sum(a) - n_a * total
    exceedances = 0
    for indices in combinations(range(n), n_a):
        statistic = n * sum(pooled[i] for i in indices) - n_a * total
        exceedances += abs(statistic) >= abs(observed)
    return ExactContrast(n_a, n_b, float(observed / (n_a * n_b)),
                         partitions, exceedances, exceedances / partitions)
