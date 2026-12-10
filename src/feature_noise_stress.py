"""Validation-only standardized feature perturbation on artificial vectors."""
from dataclasses import dataclass
from hashlib import sha256
from statistics import mean
from src.synthetic_cross_validation import participant_folds
from src.training_preprocessing import fit_preprocessor
from src.synthetic_logistic import fit_logistic
from src.probability_metrics import sigmoid, probability_metrics


@dataclass(frozen=True, slots=True)
class NoiseSummary:
    amplitude: float
    repeats: int
    eligible_cells: int
    roc_auc: float
    average_precision: float
    brier_score: float


def _perturb(vector, observed, identifier, names, amplitude, repeat, seed):
    """Bounded uniform noise in training-standardized units; skip imputed cells."""
    result = []
    for value, present, name in zip(vector, observed, names, strict=True):
        key = repr((seed, repeat, identifier, name)).encode()
        u = int.from_bytes(sha256(key).digest()[:8], "big") / 2**64
        result.append(value + amplitude * (2*u-1) if present else value)
    return tuple(result)


def evaluate_feature_noise(rows, *, folds=5, split_seed=42, noise_seed=2030,
                           repeats=20):
    """Fit once per fold; evaluate fixed models at prespecified noise amplitudes."""
    if type(repeats) is not int or not 1 <= repeats <= 100:
        raise ValueError("Expected 1 to 100 repeats")
    if type(noise_seed) is not int:
        raise ValueError("Expected integer noise seed")
    records = {}
    for identifier, label, features in rows:
        if identifier in records:
            raise ValueError("Duplicate participant vector")
        records[identifier] = (label, features)
    splits = participant_folds(((i, r[0]) for i, r in records.items()),
                               folds=folds, seed=split_seed)
    held_out = []
    for split in splits:
        pre = fit_preprocessor(((i, records[i][1]) for i in split.train), split)
        beta = fit_logistic([pre.transform(records[i][1]) for i in split.train],
                            [records[i][0] for i in split.train])
        for i in split.test:
            label, features = records[i]
            held_out.append((i, label, pre.transform(features),
                             tuple(getattr(features, n) is not None for n in pre.names),
                             pre.names, beta))
    eligible = sum(sum(row[3]) for row in held_out)
    summaries = []
    for amplitude in (0., .25, .5, 1., 2.):
        metrics = []
        for repeat in range(1 if amplitude == 0 else repeats):
            labels, scores = [], []
            for i, label, vector, observed, names, beta in held_out:
                noisy = _perturb(vector, observed, i, names, amplitude, repeat, noise_seed)
                labels.append(label)
                scores.append(sigmoid(beta[0] + sum(b*v for b,v in zip(beta[1:], noisy))))
            metrics.append(probability_metrics(labels, scores))
        summaries.append(NoiseSummary(amplitude, len(metrics), eligible,
                         mean(m.roc_auc for m in metrics),
                         mean(m.average_precision for m in metrics),
                         mean(m.brier_score for m in metrics)))
    return tuple(summaries)
