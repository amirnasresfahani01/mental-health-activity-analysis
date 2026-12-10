"""Synthetic-only sensitivity of an unadjusted participant mean contrast.

Return aggregate diagnostics, not participant identifiers or deleted estimates.
No real-data loader, automatic exclusion, uncertainty interval, or authorization.
"""
from collections.abc import Iterable
from dataclasses import dataclass
from fractions import Fraction
from math import isfinite
from numbers import Real


@dataclass(frozen=True, slots=True)
class ContrastSensitivity:
    n_a: int
    n_b: int
    mean_difference: float
    deletions: int
    minimum_deleted_difference: float
    maximum_deleted_difference: float
    maximum_absolute_change: float
    sign_reversals: int
    zero_deleted_differences: int


def _collect(records, seen):
    values = []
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
        values.append(Fraction.from_float(number))
    return values


def leave_one_participant_out(
    group_a: Iterable[tuple[str, float]],
    group_b: Iterable[tuple[str, float]],
) -> ContrastSensitivity:
    """Compare the full A-minus-B contrast with each single-person deletion.

    At least two distinct people per group are required. Each person has
    equal weight. Exact rational arithmetic on represented floats avoids
    cancellation artifacts in sign checks. A reversal requires opposite
    nonzero signs; deleted zero estimates are counted separately.
    The range of deleted estimates is NOT a confidence interval.
    """
    seen = set()
    a, b = _collect(group_a, seen), _collect(group_b, seen)
    n_a, n_b = len(a), len(b)
    if min(n_a, n_b) < 2:
        raise ValueError("Require at least two participants per group")
    total_a, total_b = sum(a), sum(b)
    mean_a, mean_b = total_a / n_a, total_b / n_b
    full = mean_a - mean_b
    deleted = [(total_a - x) / (n_a - 1) - mean_b for x in a]
    deleted.extend(mean_a - (total_b - y) / (n_b - 1) for y in b)
    return ContrastSensitivity(
        n_a, n_b, float(full), len(deleted),
        float(min(deleted)), float(max(deleted)),
        float(max(abs(value - full) for value in deleted)),
        sum((full > 0 and value < 0) or (full < 0 and value > 0)
            for value in deleted),
        sum(value == 0 for value in deleted),
    )
