"""Conditional uncertainty of fixed synthetic out-of-fold predictions."""
import numpy as np
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss

def intervals(y, p, replicates=1000, seed=2026):
    y, p = np.asarray(y), np.asarray(p, dtype=float)
    if y.ndim != 1 or y.shape != p.shape or set(y) != {0, 1}:
        raise ValueError('Aligned binary labels required')
    if not np.isfinite(p).all() or np.any((p < 0) | (p > 1)):
        raise ValueError('Invalid probabilities')
    if type(replicates) is not int or not 100 <= replicates <= 10000:
        raise ValueError('Invalid replicate count')
    groups = [np.flatnonzero(y == k) for k in (0, 1)]
    if min(map(len, groups)) < 10:
        raise ValueError('At least ten participants per class required')
    rng = np.random.default_rng(seed)
    metrics = {'auc': roc_auc_score, 'ap': average_precision_score, 'brier': brier_score_loss}
    values = {k: [] for k in metrics}
    for _ in range(replicates):
        idx = np.concatenate([rng.choice(g, len(g), replace=True) for g in groups])
        for k, fn in metrics.items():
            values[k].append(fn(y[idx], p[idx]))
    return {k: {'estimate': float(fn(y,p)), 'interval': np.quantile(values[k], [.025,.975]).tolist()} for k,fn in metrics.items()}
