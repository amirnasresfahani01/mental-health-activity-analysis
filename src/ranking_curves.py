"""Threshold-free count coordinates for synthetic ranking curves."""
from dataclasses import dataclass
from itertools import groupby
from src.probability_metrics import probability_metrics


@dataclass(frozen=True, slots=True)
class RankingPoint:
    false_positive: int
    true_positive: int


@dataclass(frozen=True, slots=True)
class RankingCurves:
    positives: int
    negatives: int
    points: tuple[RankingPoint, ...]


def ranking_curves(labels, scores):
    """Group tied scores; omit thresholds and individual probabilities.

    Only synthetic curve outputs may be published. Small steps can still
    reveal individual class membership patterns in real datasets.
    """
    pairs = list(zip(labels, scores, strict=True))
    probability_metrics([y for y, _ in pairs], [p for _, p in pairs])
    positives = sum(y for y, _ in pairs)
    fp = tp = 0
    points = [RankingPoint(0, 0)]
    for _, group in groupby(sorted(pairs, key=lambda x: -x[1]), key=lambda x: x[1]):
        block = list(group)
        dp = sum(y for y, _ in block)
        tp += dp
        fp += len(block) - dp
        points.append(RankingPoint(fp, tp))
    return RankingCurves(positives, len(pairs)-positives, tuple(points))


def curve_areas(curves):
    """Return trapezoidal ROC area and noninterpolated average precision."""
    auc = ap = 0.0
    for a, b in zip(curves.points, curves.points[1:]):
        auc += (b.false_positive-a.false_positive)*(a.true_positive+b.true_positive)/2
        ap += ((b.true_positive-a.true_positive)/curves.positives
               * b.true_positive/(b.true_positive+b.false_positive))
    return auc/(curves.positives*curves.negatives), ap
