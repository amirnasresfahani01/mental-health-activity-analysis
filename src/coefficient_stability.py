"""Descriptive coefficient stability across synthetic training folds."""
from dataclasses import dataclass
from math import isfinite
from statistics import mean, pstdev
from src.training_preprocessing import FEATURE_NAMES


@dataclass(frozen=True, slots=True)
class CoefficientSummary:
    feature: str
    retained_folds: int
    positive_folds: int
    negative_folds: int
    zero_folds: int
    mean: float
    population_sd: float
    minimum: float
    maximum: float


def summarize_coefficients(fold_coefficients):
    """Summarize standardized slopes by feature name, excluding intercepts.

    Missing columns are not treated as zero coefficients. Folds overlap in
    training membership; their spread is descriptive, not a standard error.
    Only artificial-fixture outputs are authorized for public reporting.
    """
    values = {name: [] for name in FEATURE_NAMES}
    count = 0
    for names, slopes in fold_coefficients:
        names, slopes = tuple(names), tuple(slopes)
        if (not names or len(names) != len(set(names))
                or any(name not in values for name in names)
                or len(names) != len(slopes)
                or not all(isfinite(v) for v in slopes)):
            raise ValueError("Invalid aligned feature slopes")
        count += 1
        for name, slope in zip(names, slopes):
            values[name].append(float(slope))
    if not count:
        raise ValueError("At least one fitted fold required")
    return tuple(CoefficientSummary(
        name, len(v), sum(x > 0 for x in v), sum(x < 0 for x in v),
        sum(x == 0 for x in v), mean(v), pstdev(v), min(v), max(v))
        for name, v in values.items() if v)
