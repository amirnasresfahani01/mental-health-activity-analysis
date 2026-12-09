"""Fixed regularized logistic baseline for synthetic participant features."""
from dataclasses import dataclass
from math import isfinite
from typing import Iterable

from src.integrated_features import SyntheticFeatures
from src.participant_split import ParticipantSplit, split_participants
from src.training_preprocessing import fit_preprocessor


@dataclass(frozen=True, slots=True)
class BinaryMetrics:
    tn: int
    fp: int
    fn: int
    tp: int
    accuracy: float
    precision: float | None
    recall: float | None
    f1: float | None


def binary_metrics(labels, predictions):
    pairs = list(zip(labels, predictions, strict=True))
    if not pairs or any(type(v) is not int or v not in (0, 1)
                        for pair in pairs for v in pair):
        raise ValueError("Expected nonempty aligned binary integer labels")
    tn, fp, fn, tp = (pairs.count(pair) for pair in ((0, 0), (0, 1), (1, 0), (1, 1)))
    return BinaryMetrics(tn, fp, fn, tp, (tn+tp)/len(pairs),
                         tp/(tp+fp) if tp+fp else None,
                         tp/(tp+fn) if tp+fn else None,
                         2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None)


def fit_logistic(matrix, labels, *, penalty=0.1, max_iterations=100):
    """Minimize mean logistic loss plus L2 penalty (intercept unpenalized).

    Damped Newton updates with backtracking; reject nonconvergence.
    """
    import numpy as np
    x = np.asarray(matrix, dtype=float)
    y = np.asarray(labels, dtype=float)
    if (x.ndim != 2 or not x.shape[0] or not x.shape[1]
            or y.shape != (len(x),) or not np.isfinite(x).all()
            or set(y.tolist()) != {0.0, 1.0}):
        raise ValueError("Expected finite matrix and both binary classes")
    if not isfinite(penalty) or penalty <= 0 or type(max_iterations) is not int or max_iterations < 1:
        raise ValueError("Invalid optimizer configuration")
    x = np.column_stack((np.ones(len(x)), x))
    reg = np.full(x.shape[1], penalty)
    reg[0] = 0
    beta = np.zeros(x.shape[1])

    def loss(b):
        z = x @ b
        return float(np.mean(np.logaddexp(0, z) - y*z) + .5*np.dot(reg*b, b))

    for _ in range(max_iterations):
        z = x @ beta
        p = np.exp(-np.logaddexp(0, -z))
        grad = x.T @ (p-y)/len(x) + reg*beta
        if np.max(np.abs(grad)) < 1e-8:
            return tuple(float(v) for v in beta)
        h = (x.T * (p*(1-p))) @ x / len(x) + np.diag(reg)
        step = np.linalg.solve(h, grad)
        old = loss(beta)
        rate = 1.0
        for _ in range(40):
            candidate = beta-rate*step
            if loss(candidate) <= old - 1e-4*rate*float(grad @ step):
                beta = candidate
                break
            rate *= .5
        else:
            raise RuntimeError("Logistic line search failed")
    raise RuntimeError("Logistic optimizer did not converge")


@dataclass(frozen=True, slots=True)
class BaselineResult:
    train_count: int
    test_count: int
    feature_names: tuple[str, ...]
    majority: BinaryMetrics
    logistic: BinaryMetrics


def evaluate_baseline(rows: Iterable[tuple[str, int, SyntheticFeatures]],
                      *, seed: int = 42) -> BaselineResult:
    """Fixed synthetic holdout comparison; one vector per participant."""
    records = {}
    for identifier, label, features in rows:
        if identifier in records:
            raise ValueError("Duplicate participant vector")
        records[identifier] = (label, features)
    split = split_participants(((i, label) for i, (label, _) in records.items()), seed=seed)
    pre = fit_preprocessor(((i, records[i][1]) for i in split.train), split)
    train_y = [records[i][0] for i in split.train]
    beta = fit_logistic([pre.transform(records[i][1]) for i in split.train], train_y)
    test_y = [records[i][0] for i in split.test]
    predictions = [int(beta[0] + sum(b*v for b,v in zip(beta[1:], pre.transform(records[i][1]))) >= 0)
                   for i in split.test]
    majority = int(sum(train_y)*2 > len(train_y))
    return BaselineResult(len(split.train), len(split.test), pre.names,
                          binary_metrics(test_y, [majority]*len(test_y)),
                          binary_metrics(test_y, predictions))
