"""Aggregate probability metrics for synthetic binary evaluation."""
from dataclasses import dataclass
from itertools import groupby
from math import exp, fsum, isfinite
from numbers import Real


@dataclass(frozen=True, slots=True)
class CalibrationBin:
    count: int
    mean_probability: float | None
    observed_fraction: float | None


@dataclass(frozen=True, slots=True)
class ProbabilityMetrics:
    roc_auc: float
    average_precision: float
    brier_score: float
    calibration: tuple[CalibrationBin, ...]


def sigmoid(z):
    if not isfinite(z):
        raise ValueError("Expected finite logit")
    if z >= 0:
        return 1 / (1 + exp(-z))
    e = exp(z)
    return e / (1 + e)


def probability_metrics(labels, probabilities, *, bins=5):
    """ROC AUC with half-credit ties; noninterpolated AP; Brier and reliability bins."""
    if type(bins) is not int or not 1 <= bins <= 100:
        raise ValueError("Expected 1 to 100 bins")
    pairs = list(zip(labels, probabilities, strict=True))
    if not pairs or any(type(y) is not int or y not in (0, 1)
                        or isinstance(p, bool) or not isinstance(p, Real)
                        or not isfinite(p) or not 0 <= p <= 1 for y, p in pairs):
        raise ValueError("Expected aligned binary labels and finite probabilities")
    positives = sum(y for y, _ in pairs)
    negatives = len(pairs) - positives
    if not positives or not negatives:
        raise ValueError("Both classes required for ranking metrics")
    tp = fp = 0
    area = ap = 0.0
    for _, group in groupby(sorted(pairs, key=lambda x: -x[1]), key=lambda x: x[1]):
        block = list(group)
        dp = sum(y for y, _ in block)
        dn = len(block) - dp
        area += dn * (tp + dp/2)
        tp += dp
        fp += dn
        ap += dp/positives * tp/(tp+fp)
    buckets = [[] for _ in range(bins)]
    for y, p in pairs:
        buckets[min(bins-1, int(p*bins))].append((y, p))
    reliability = tuple(CalibrationBin(len(b), fsum(p for _, p in b)/len(b),
                                       sum(y for y, _ in b)/len(b))
                        if b else CalibrationBin(0, None, None) for b in buckets)
    return ProbabilityMetrics(area/(positives*negatives), ap,
                              fsum((p-y)**2 for y, p in pairs)/len(pairs), reliability)
