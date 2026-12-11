"""Outcome-free numerical design diagnostics; outputs remain private."""
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class CollinearitySummary:
    observations: int
    predictors: int
    numerical_rank: int
    standardized_condition_number: float | None
    variance_inflation_factors: tuple[float, ...] | None


def assess_collinearity(design) -> CollinearitySummary:
    """Expect an intercept-first design; center and normalize predictors.

    VIFs are diagonal entries of the inverse predictor correlation matrix.
    A singular or constant predictor design returns unavailable diagnostics.
    No outcome, identifiers, automatic thresholds or variable selection.
    """
    x = np.asarray(design, dtype=float)
    if x.ndim != 2 or x.shape[1] < 2 or x.shape[0] <= x.shape[1]:
        raise ValueError("Expected intercept and predictors with positive residual df")
    if not np.isfinite(x).all() or not np.all(x[:, 0] == 1):
        raise ValueError("Expected finite design with first column equal to one")
    n, p = x.shape
    predictors = x[:, 1:]
    # Scale before centering to avoid overflow for large finite values.
    scales = np.max(np.abs(predictors), axis=0)
    scaled = predictors / np.where(scales == 0, 1, scales)
    centered = scaled - scaled.mean(axis=0)
    norms = np.linalg.norm(centered, axis=0)
    z = centered / np.where(norms == 0, 1, norms)
    _, s, vt = np.linalg.svd(z, full_matrices=False)
    tolerance = np.finfo(float).eps * max(z.shape) * s[0]
    rank = int(np.sum(s > tolerance))
    if rank != p - 1:
        return CollinearitySummary(n, p-1, rank, None, None)
    condition = float(s[0] / s[-1])
    vif = np.sum((vt.T / s) ** 2, axis=1)
    if not np.isfinite(vif).all() or not np.isfinite(condition):
        raise ValueError("Nonfinite collinearity diagnostic")
    return CollinearitySummary(n, p-1, rank, condition,
                               tuple(map(float, np.maximum(vif, 1.))))
