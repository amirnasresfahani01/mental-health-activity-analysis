"""Held-out permutation diagnostics for artificial participant features."""
from dataclasses import dataclass
from math import isfinite, fsum
from random import Random
from statistics import mean, pstdev
from src.probability_metrics import sigmoid
from src.training_preprocessing import FEATURE_NAMES


@dataclass(frozen=True, slots=True)
class PermutationSummary:
    feature: str
    retained_folds: int
    evaluations: int
    mean_brier_increase: float
    population_sd: float
    minimum: float
    maximum: float


def fold_permutations(names, matrix, labels, beta, *, seed=42, repeats=20):
    """Shuffle one transformed validation column at a time; never refit."""
    names, matrix, labels, beta = tuple(names), tuple(map(tuple, matrix)), tuple(labels), tuple(beta)
    if (type(seed) is not int or type(repeats) is not int or not 1 <= repeats <= 100
            or not names or len(set(names)) != len(names)
            or any(n not in FEATURE_NAMES for n in names)
            or len(matrix) < 2 or len(matrix) != len(labels)
            or len(beta) != len(names)+1
            or any(len(row) != len(names) for row in matrix)
            or any(type(y) is not int or y not in (0, 1) for y in labels)
            or not all(isfinite(v) for row in matrix for v in row)
            or not all(isfinite(v) for v in beta)):
        raise ValueError("Invalid aligned validation matrix or configuration")

    def loss(column=None, permutation=None):
        return fsum((sigmoid(beta[0] + sum(
            b*(matrix[permutation[i]][j] if j == column else v)
            for j, (b, v) in enumerate(zip(beta[1:], row))))-labels[i])**2
                    for i, row in enumerate(matrix))/len(matrix)

    baseline = loss()
    rng = Random(seed)
    permutations = []
    for _ in range(repeats):
        order = list(range(len(matrix)))
        rng.shuffle(order)
        permutations.append(order)
    return tuple((name, tuple(loss(j, order)-baseline for order in permutations))
                 for j, name in enumerate(names))


def summarize_permutations(folds):
    """Equal-weight fold-repeat summaries; absent features are not zero."""
    values = {n: [] for n in FEATURE_NAMES}
    counts = dict.fromkeys(FEATURE_NAMES, 0)
    for fold in folds:
        seen = set()
        for name, changes in fold:
            changes = tuple(changes)
            if name not in values or name in seen or not changes or not all(isfinite(v) for v in changes):
                raise ValueError("Invalid fold permutation results")
            seen.add(name)
            counts[name] += 1
            values[name].extend(changes)
    return tuple(PermutationSummary(n, counts[n], len(v), mean(v), pstdev(v), min(v), max(v))
                 for n, v in values.items() if v)
