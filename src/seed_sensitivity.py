"""Repeated fixed-model evaluation on artificial participants."""
from dataclasses import dataclass
from statistics import mean, pstdev
from src.synthetic_cross_validation import evaluate_cross_validation


@dataclass(frozen=True, slots=True)
class SeedResult:
    seed: int
    accuracy: float
    roc_auc: float
    average_precision: float
    brier_score: float
    majority_accuracy: float
    prevalence_brier: float


@dataclass(frozen=True, slots=True)
class MetricSpread:
    metric: str
    mean: float
    population_sd: float
    minimum: float
    maximum: float


@dataclass(frozen=True, slots=True)
class SeedSensitivity:
    folds: int
    runs: tuple[SeedResult, ...]
    spread: tuple[MetricSpread, ...]


def evaluate_seed_sensitivity(rows, *, seeds=tuple(range(42, 52)), folds=5):
    """Refit fixed pipeline for every prespecified split, retaining all runs."""
    seeds = tuple(seeds)
    if (not 2 <= len(seeds) <= 100
            or any(type(s) is not int for s in seeds)
            or len(set(seeds)) != len(seeds)):
        raise ValueError("Expected 2 to 100 distinct integer seeds")
    records = tuple(rows)
    runs = []
    for seed in seeds:
        r = evaluate_cross_validation(records, folds=folds, seed=seed)
        runs.append(SeedResult(seed, r.pooled_logistic.accuracy,
                               r.logistic_probability.roc_auc,
                               r.logistic_probability.average_precision,
                               r.logistic_probability.brier_score,
                               r.pooled_majority.accuracy,
                               r.prevalence_probability.brier_score))
    spread = []
    for name in ("accuracy", "roc_auc", "average_precision", "brier_score",
                 "majority_accuracy", "prevalence_brier"):
        values = [getattr(r, name) for r in runs]
        spread.append(MetricSpread(name, mean(values), pstdev(values),
                                   min(values), max(values)))
    return SeedSensitivity(folds, tuple(runs), tuple(spread))
