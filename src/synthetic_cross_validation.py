"""Fixed stratified cross-validation for artificial participant vectors."""
from dataclasses import dataclass
from hashlib import sha256
from typing import Iterable

from src.integrated_features import SyntheticFeatures
from src.participant_split import ParticipantSplit
from src.synthetic_logistic import BinaryMetrics, binary_metrics, fit_logistic
from src.training_preprocessing import fit_preprocessor


def participant_folds(rows, *, folds=5, seed=42):
    """Assign each unique participant to exactly one validation fold."""
    if type(folds) is not int or folds < 2 or type(seed) is not int:
        raise ValueError("Invalid folds or seed")
    labels = {}
    for identifier, label in rows:
        if not isinstance(identifier, str) or not identifier.strip():
            raise ValueError("Expected nonempty participant ID")
        if type(label) is not int or label not in (0, 1):
            raise ValueError("Expected binary integer label")
        if identifier in labels and labels[identifier] != label:
            raise ValueError("Conflicting participant labels")
        labels[identifier] = label
    buckets = [[] for _ in range(folds)] if folds <= len(labels) else []
    if not buckets:
        raise ValueError("Too many folds")
    for label in (0, 1):
        ids = sorted((i for i in labels if labels[i] == label),
                     key=lambda i: (sha256(f"{seed}:{i}".encode()).digest(), i))
        if len(ids) < folds:
            raise ValueError("Each class needs at least one participant per fold")
        for index, identifier in enumerate(ids):
            buckets[index % folds].append(identifier)
    return tuple(ParticipantSplit(tuple(sorted(labels.keys() - set(bucket))),
                                  tuple(sorted(bucket))) for bucket in buckets)


@dataclass(frozen=True, slots=True)
class CrossValidationResult:
    fold_sizes: tuple[int, ...]
    fold_majority: tuple[BinaryMetrics, ...]
    fold_logistic: tuple[BinaryMetrics, ...]
    pooled_majority: BinaryMetrics
    pooled_logistic: BinaryMetrics


def evaluate_cross_validation(rows: Iterable[tuple[str, int, SyntheticFeatures]],
                              *, folds=5, seed=42) -> CrossValidationResult:
    """Refit preprocessing and fixed logistic model independently per fold.

    Returns aggregate metrics only, not participant IDs or predictions.
    No hyperparameter selection or independent external holdout is performed.
    """
    records = {}
    for identifier, label, features in rows:
        if identifier in records:
            raise ValueError("Duplicate participant vector")
        records[identifier] = (label, features)
    splits = participant_folds(((i, r[0]) for i, r in records.items()),
                               folds=folds, seed=seed)
    pooled_y, pooled_majority, pooled_logistic = [], [], []
    majority_metrics, logistic_metrics = [], []
    for split in splits:
        pre = fit_preprocessor(((i, records[i][1]) for i in split.train), split)
        y = [records[i][0] for i in split.train]
        beta = fit_logistic([pre.transform(records[i][1]) for i in split.train], y)
        truth = [records[i][0] for i in split.test]
        baseline = [int(2*sum(y) > len(y))] * len(truth)
        predictions = [int(beta[0] + sum(b*v for b,v in zip(
            beta[1:], pre.transform(records[i][1]))) >= 0) for i in split.test]
        majority_metrics.append(binary_metrics(truth, baseline))
        logistic_metrics.append(binary_metrics(truth, predictions))
        pooled_y.extend(truth)
        pooled_majority.extend(baseline)
        pooled_logistic.extend(predictions)
    return CrossValidationResult(tuple(len(s.test) for s in splits),
                                 tuple(majority_metrics), tuple(logistic_metrics),
                                 binary_metrics(pooled_y, pooled_majority),
                                 binary_metrics(pooled_y, pooled_logistic))
