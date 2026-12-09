"""Conditional participant bootstrap for artificial out-of-fold predictions."""
from dataclasses import dataclass
from math import floor, ceil
from random import Random

from src.probability_metrics import probability_metrics, sigmoid
from src.synthetic_cross_validation import participant_folds
from src.synthetic_logistic import fit_logistic
from src.training_preprocessing import fit_preprocessor


@dataclass(frozen=True, slots=True)
class MetricInterval:
    metric: str
    estimate: float
    lower: float
    upper: float


@dataclass(frozen=True, slots=True)
class BootstrapResult:
    participant_count: int
    folds: int
    split_seed: int
    bootstrap_seed: int
    repeats: int
    intervals: tuple[MetricInterval, ...]


def _percentile(values, q):
    ordered = sorted(values)
    index = (len(ordered) - 1) * q
    low, high = floor(index), ceil(index)
    return ordered[low] + (index - low) * (ordered[high] - ordered[low])


def _metrics(pairs):
    y, p = zip(*pairs)
    m = probability_metrics(y, p)
    return (m.roc_auc, m.average_precision, m.brier_score)


def evaluate_participant_bootstrap(rows, *, folds=5, split_seed=42,
                                   bootstrap_seed=2028, repeats=2000):
    """Fixed OOF prediction bootstrap, stratified by original binary label.

    Nominal 95% percentile intervals describe conditional resampling spread.
    They do not capture training/refit uncertainty or guarantee coverage.
    Only aggregate summaries leave this function; use artificial data only.
    """
    if type(repeats) is not int or not 2 <= repeats <= 10000:
        raise ValueError("Expected 2 to 10000 resamples")
    if type(bootstrap_seed) is not int:
        raise ValueError("Expected integer bootstrap seed")
    records = {}
    for identifier, label, features in rows:
        if identifier in records:
            raise ValueError("Duplicate participant vector")
        records[identifier] = (label, features)
    splits = participant_folds(((i, r[0]) for i, r in records.items()),
                               folds=folds, seed=split_seed)
    predictions = {}
    for split in splits:
        pre = fit_preprocessor(((i, records[i][1]) for i in split.train), split)
        beta = fit_logistic([pre.transform(records[i][1]) for i in split.train],
                            [records[i][0] for i in split.train])
        for i in split.test:
            label, features = records[i]
            z = beta[0] + sum(b*v for b, v in zip(beta[1:], pre.transform(features)))
            predictions[i] = (label, sigmoid(z))
    pairs = [predictions[i] for i in sorted(predictions)]
    groups = tuple([pair for pair in pairs if pair[0] == label]
                   for label in (0, 1))
    estimate = _metrics(pairs)
    rng = Random(bootstrap_seed)
    draws = [[], [], []]
    for _ in range(repeats):
        sample = [rng.choice(group) for group in groups for _ in group]
        for target, value in zip(draws, _metrics(sample), strict=True):
            target.append(value)
    intervals = tuple(MetricInterval(name, point, _percentile(values, .025),
                                     _percentile(values, .975))
                      for name, point, values in zip(
                          ("roc_auc", "average_precision", "brier_score"),
                          estimate, draws, strict=True))
    return BootstrapResult(len(pairs), folds, split_seed, bootstrap_seed,
                           repeats, intervals)
