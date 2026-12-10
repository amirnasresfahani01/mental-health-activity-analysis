"""Grouped full-refit bootstrap sensitivity for artificial participants."""
from collections import Counter
from dataclasses import dataclass
from random import Random

from src.participant_bootstrap import MetricInterval, _percentile
from src.participant_split import ParticipantSplit
from src.synthetic_cross_validation import participant_folds, evaluate_cross_validation
from src.training_preprocessing import fit_preprocessor
from src.synthetic_logistic import fit_logistic
from src.probability_metrics import sigmoid, probability_metrics


@dataclass(frozen=True, slots=True)
class RefitResult:
    participant_count: int
    folds: int
    split_seed: int
    bootstrap_seed: int
    attempted: int
    completed: int
    insufficient_unique: int
    intervals: tuple[MetricInterval, ...]


def _expand_split(split, counts):
    """Expand only after original participant groups have been separated."""
    if set(split.train) & set(split.test):
        raise ValueError("Participant leakage")
    train = tuple((i, k) for i in split.train for k in range(counts[i]))
    test = tuple((i, k) for i in split.test for k in range(counts[i]))
    return train, test


def _evaluate_draw(records, counts, folds, seed):
    splits = participant_folds(((i, records[i][0]) for i in counts),
                               folds=folds, seed=seed)
    labels, scores = [], []
    for split in splits:
        train, test = _expand_split(split, counts)
        # Unique synthetic copy IDs satisfy the existing preprocessing API.
        # They are assigned after group splitting and never leave this function.
        aliases = ParticipantSplit(tuple(str(j) for j in range(len(train))),
                                   tuple(str(len(train)+j) for j in range(len(test))))
        pre = fit_preprocessor(((alias, records[i][1])
                               for alias, (i, _) in zip(aliases.train, train, strict=True)),
                               aliases)
        beta = fit_logistic([pre.transform(records[i][1]) for i, _ in train],
                            [records[i][0] for i, _ in train])
        for i, _ in test:
            label, features = records[i]
            z = beta[0] + sum(b*v for b,v in zip(beta[1:], pre.transform(features)))
            labels.append(label)
            scores.append(sigmoid(z))
    return probability_metrics(labels, scores)


def evaluate_refit_bootstrap(rows, *, folds=5, split_seed=42,
                             bootstrap_seed=2031, repeats=200):
    """Resample participants within class, regroup copies, refit every fold.

    Percentile spreads are descriptive, not coverage-validated confidence
    intervals or independent external validation. Artificial input only.
    """
    if type(repeats) is not int or not 2 <= repeats <= 1000:
        raise ValueError("Expected 2 to 1000 draws")
    if type(bootstrap_seed) is not int:
        raise ValueError("Expected integer bootstrap seed")
    records = {}
    for i, label, features in rows:
        if i in records:
            raise ValueError("Duplicate participant vector")
        records[i] = (label, features)
    baseline = evaluate_cross_validation(
        ((i, *r) for i, r in records.items()), folds=folds, seed=split_seed
    ).logistic_probability
    groups = tuple(sorted(i for i, r in records.items() if r[0] == label)
                   for label in (0, 1))
    rng = Random(bootstrap_seed)
    names = ("roc_auc", "average_precision", "brier_score")
    draws = [[], [], []]
    skipped = 0
    for _ in range(repeats):
        counts = Counter(rng.choice(group) for group in groups for _ in group)
        if any(sum(i in counts for i in group) < folds for group in groups):
            skipped += 1
            continue
        result = _evaluate_draw(records, counts, folds, split_seed)
        for values, name in zip(draws, names, strict=True):
            values.append(getattr(result, name))
    if repeats - skipped < 2:
        raise ValueError("Fewer than two feasible bootstrap draws")
    intervals = tuple(MetricInterval(name, getattr(baseline, name),
                                     _percentile(values, .025),
                                     _percentile(values, .975))
                      for name, values in zip(names, draws, strict=True))
    return RefitResult(len(records), folds, split_seed, bootstrap_seed,
                       repeats, repeats-skipped, skipped, intervals)
