"""Synthetic-only reference implementation of OLS with HC3 covariance.

This numerical kernel does not load human data or establish model feasibility.
"""
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class RegressionSummary:
    observations: int
    parameters: int
    residual_df: int
    coefficients: tuple[float, ...]
    hc3_standard_errors: tuple[float, ...]
    max_leverage: float
    condition_number: float
    hc3_covariance: tuple[tuple[float, ...], ...]


def fit_hc3(design, outcome) -> RegressionSummary:
    """Fit a full-rank design using SVD and return aggregate diagnostics.

    The caller supplies the intercept and verified coding. The implementation
    deliberately omits p-values and intervals until an inference plan is frozen.
    """
    x = np.asarray(design, dtype=float)
    y = np.asarray(outcome, dtype=float)
    if x.ndim != 2 or y.ndim != 1 or x.shape[0] != y.shape[0]:
        raise ValueError("Expected a two-dimensional design and aligned vector")
    n, p = x.shape
    if p < 1 or n <= p:
        raise ValueError("Positive residual degrees of freedom required")
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Inputs must be finite")
    u, s, vt = np.linalg.svd(x, full_matrices=False)
    tolerance = np.finfo(float).eps * max(n, p) * s[0]
    if s[-1] <= tolerance:
        raise ValueError("Rank-deficient design")
    inverse = (vt.T / s) @ u.T
    beta = inverse @ y
    residual = y - x @ beta
    leverage = np.sum(u * u, axis=1)
    if np.any(1 - leverage <= 1e-10):
        raise ValueError("HC3 undefined for unit or near-unit leverage")
    scaled = inverse * (residual / (1 - leverage))
    covariance = scaled @ scaled.T
    se = np.sqrt(np.diag(covariance))
    condition = float(s[0] / s[-1])
    if not np.isfinite(beta).all() or not np.isfinite(covariance).all() or not np.isfinite(se).all() or not np.isfinite(condition):
        raise ValueError("Nonfinite numerical result")
    return RegressionSummary(n, p, n-p, tuple(map(float, beta)),
                             tuple(map(float, se)), float(leverage.max()), condition,
                             tuple(tuple(map(float, row)) for row in covariance))
