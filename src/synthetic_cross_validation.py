"""Fixed stratified cross-validation for artificial participant vectors."""
from dataclasses import dataclass
from hashlib import sha256
from typing import Iterable

from src.integrated_features import SyntheticFeatures
from src.participant_split import ParticipantSplit
from src.synthetic_logistic import BinaryMetrics, binary_metrics, fit_logistic
from src.training_preprocessing import fit_preprocessor
from src.probability_metrics import ProbabilityMetrics, probability_metrics, sigmoid
from src.ranking_curves import RankingCurves, ranking_curves
from src.coefficient_stability import CoefficientSummary, summarize_coefficients
from src.permutation_importance import PermutationSummary, fold_permutations, summarize_permutations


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
    logistic_probability: ProbabilityMetrics
    prevalence_probability: ProbabilityMetrics
    logistic_curves: RankingCurves | None = None
    coefficient_stability: tuple[CoefficientSummary, ...] | None = None
    permutation_importance: tuple[PermutationSummary, ...] | None = None


def evaluate_cross_validation(rows: Iterable[tuple[str, int, SyntheticFeatures]],
                              *, folds=5, seed=42, include_synthetic_curves=False,
                              include_synthetic_coefficients=False,
                              include_synthetic_permutations=False) -> CrossValidationResult:
    """Refit preprocessing and fixed logistic model independently per fold.

    Returns aggregate metrics only, not participant IDs or predictions.
    No hyperparameter selection or independent external holdout is performed.
    """
    # Explicit opt-in is for artificial fixtures only; not a privacy guarantee.
    records = {}
    for identifier, label, features in rows:
        if identifier in records:
            raise ValueError("Duplicate participant vector")
        records[identifier] = (label, features)
    splits = participant_folds(((i, r[0]) for i, r in records.items()),
                               folds=folds, seed=seed)
    pooled_y, pooled_majority, pooled_logistic = [], [], []
    majority_metrics, logistic_metrics = [], []
    scores, prevalence_scores = [], []
    coefficients, permutations = [], []
    for fold_index, split in enumerate(splits):
        pre = fit_preprocessor(((i, records[i][1]) for i in split.train), split)
        y = [records[i][0] for i in split.train]
        beta = fit_logistic([pre.transform(records[i][1]) for i in split.train], y)
        if include_synthetic_coefficients:
            coefficients.append((pre.names, beta[1:]))
        truth = [records[i][0] for i in split.test]
        baseline = [int(2*sum(y) > len(y))] * len(truth)
        validation = [pre.transform(records[i][1]) for i in split.test]
        if include_synthetic_permutations:
            permutations.append(fold_permutations(pre.names, validation, truth, beta,
                                                  seed=seed+fold_index))
        logits = [beta[0] + sum(b*v for b,v in zip(beta[1:], row)) for row in validation]
        predictions = [int(z >= 0) for z in logits]
        scores.extend(sigmoid(z) for z in logits)
        prevalence_scores.extend([sum(y)/len(y)] * len(truth))
        majority_metrics.append(binary_metrics(truth, baseline))
        logistic_metrics.append(binary_metrics(truth, predictions))
        pooled_y.extend(truth)
        pooled_majority.extend(baseline)
        pooled_logistic.extend(predictions)
    return CrossValidationResult(tuple(len(s.test) for s in splits),
                                 tuple(majority_metrics), tuple(logistic_metrics),
                                 binary_metrics(pooled_y, pooled_majority),
                                 binary_metrics(pooled_y, pooled_logistic),
                                 probability_metrics(pooled_y, scores),
                                 probability_metrics(pooled_y, prevalence_scores),
                                 ranking_curves(pooled_y, scores) if include_synthetic_curves else None,
                                 summarize_coefficients(coefficients) if include_synthetic_coefficients else None,
                                 summarize_permutations(permutations) if include_synthetic_permutations else None)
