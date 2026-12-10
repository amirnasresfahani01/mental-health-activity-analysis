"""Holm step-down adjustment for a prespecified family of valid p-values.

Synthetic numerical reference; does not choose hypotheses, alpha, or family.
"""
from collections.abc import Iterable
from math import isfinite
from numbers import Real


def holm_adjust(p_values: Iterable[float]) -> tuple[float, ...]:
    """Return familywise-error adjusted p-values in original input order.

    All planned family members must be represented by valid p-values.
    Missing/undefined values fail closed; no automatic removal or selection.
    Strong FWER control assumes valid marginal p-values; no independence
    assumption is needed. The function does not validate scientific design.
    """
    values = []
    for value in p_values:
        if isinstance(value, bool) or not isinstance(value, Real):
            raise ValueError("Expected numeric p-value")
        try:
            number = float(value)
        except (OverflowError, ValueError):
            raise ValueError("Expected finite p-value in [0, 1]") from None
        if not isfinite(number) or not 0 <= number <= 1:
            raise ValueError("Expected finite p-value in [0, 1]")
        values.append(number)
    if not values:
        raise ValueError("Hypothesis family must not be empty")
    m = len(values)
    adjusted = [0.0] * m
    running = 0.0
    for rank, index in enumerate(sorted(range(m), key=values.__getitem__)):
        running = max(running, min(1.0, (m - rank) * values[index]))
        adjusted[index] = running
    return tuple(adjusted)
