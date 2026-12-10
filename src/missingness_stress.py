"""Validation-only missing-feature stress test for artificial participants."""
from dataclasses import dataclass, replace
from hashlib import sha256
from statistics import mean
from src.synthetic_cross_validation import participant_folds
from src.training_preprocessing import fit_preprocessor
from src.synthetic_logistic import fit_logistic
from src.probability_metrics import sigmoid, probability_metrics


@dataclass(frozen=True, slots=True)
class StressSummary:
    fraction: float
    repeats: int
    eligible_cells: int
    mean_masked_cells: float
    roc_auc: float
    average_precision: float
    brier_score: float


def _mask(features, names, identifier, fraction, repeat, seed):
    changes = {}
    for name in names:
        if getattr(features, name) is not None:
            key = repr((seed, repeat, identifier, name)).encode()
            u = int.from_bytes(sha256(key).digest()[:8], "big") / 2**64
            if u < fraction:
                changes[name] = None
    return replace(features, **changes), len(changes)


def evaluate_missingness(rows, *, folds=5, split_seed=42, mask_seed=2029,
                         repeats=20):
    """Fixed models; nested random validation-only masks; aggregate outputs."""
    if type(repeats) is not int or not 1 <= repeats <= 100:
        raise ValueError("Expected 1 to 100 repeats")
    if type(mask_seed) is not int:
        raise ValueError("Expected integer mask seed")
    records = {}
    for identifier, label, features in rows:
        if identifier in records:
            raise ValueError("Duplicate participant vector")
        records[identifier] = (label, features)
    splits = participant_folds(((i, r[0]) for i, r in records.items()),
                               folds=folds, seed=split_seed)
    fitted = []
    eligible = 0
    for split in splits:
        pre = fit_preprocessor(((i, records[i][1]) for i in split.train), split)
        beta = fit_logistic([pre.transform(records[i][1]) for i in split.train],
                            [records[i][0] for i in split.train])
        fitted.append((split, pre, beta))
        eligible += sum(getattr(records[i][1], n) is not None
                        for i in split.test for n in pre.names)
    summaries = []
    for fraction in (0., .1, .25, .5, 1.):
        metrics, counts = [], []
        for repeat in range(1 if fraction == 0 else repeats):
            labels, scores, count = [], [], 0
            for split, pre, beta in fitted:
                for i in split.test:
                    label, features = records[i]
                    masked, n = _mask(features, pre.names, i, fraction,
                                      repeat, mask_seed)
                    count += n
                    z = beta[0] + sum(b*v for b, v in zip(
                        beta[1:], pre.transform(masked)))
                    labels.append(label)
                    scores.append(sigmoid(z))
            metrics.append(probability_metrics(labels, scores))
            counts.append(count)
        summaries.append(StressSummary(
            fraction, len(metrics), eligible, mean(counts),
            mean(m.roc_auc for m in metrics),
            mean(m.average_precision for m in metrics),
            mean(m.brier_score for m in metrics)))
    return tuple(summaries)
