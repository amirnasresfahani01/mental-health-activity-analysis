"""Stratified bootstrap of fixed synthetic out-of-fold predictions."""
import numpy as np
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss

def intervals(y, probabilities, *, replicates=1000, seed=2026):
    y=np.asarray(y)
    p=np.asarray(probabilities,dtype=float)
    if y.ndim!=1 or p.shape!=y.shape or set(y.tolist())!={0,1}:
        raise ValueError("Expected aligned binary labels and probabilities")
    if not np.isfinite(p).all() or np.any((p<0)|(p>1)):
        raise ValueError("Invalid probabilities")
    if type(replicates) is not int or not 1000<=replicates<=100000:
        raise ValueError("Invalid replicate count")
    groups=[np.flatnonzero(y==k) for k in (0,1)]
    if min(map(len,groups))<2:
        raise ValueError("Insufficient class counts")
    rng=np.random.default_rng(seed)
    metrics={"auc":roc_auc_score,"ap":average_precision_score,"brier":brier_score_loss}
    draws={k:[] for k in metrics}
    for _ in range(replicates):
        idx=np.concatenate([rng.choice(g,len(g),replace=True) for g in groups])
        for k,fn in metrics.items():
            draws[k].append(fn(y[idx],p[idx]))
    return {k:{"point":float(fn(y,p)),"interval":np.quantile(draws[k],[.025,.975]).tolist()} for k,fn in metrics.items()}
