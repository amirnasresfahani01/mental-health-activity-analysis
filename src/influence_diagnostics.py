"""Synthetic-only aggregate OLS influence diagnostics."""
from dataclasses import dataclass
import numpy as np

from src.adjusted_regression import fit_hc3


@dataclass(frozen=True)
class InfluenceSummary:
    observations: int
    residual_df: int
    residual_rmse: float
    max_leverage: float
    max_cooks_distance: float | None
    max_abs_deleted_coefficient_change: tuple[float, ...]
    high_leverage_count: int
    cooks_screen_count: int | None


def summarize_influence(design, outcome) -> InfluenceSummary:
    """Return aggregate diagnostics; do not emit row-level values or identifiers.

    The conventional 2p/n and 4/n screening heuristics are not deletion rules.
    Cook's distance is omitted for a numerically exact fit.
    """
    fit = fit_hc3(design, outcome)
    x = np.asarray(design, dtype=float)
    y = np.asarray(outcome, dtype=float)
    n, p = x.shape
    u, s, vt = np.linalg.svd(x, full_matrices=False)
    inverse = (vt.T / s) @ u.T
    residual = y - x @ np.asarray(fit.coefficients)
    h = np.sum(u * u, axis=1)
    mse = float(np.dot(residual, residual) / fit.residual_df)
    changes = inverse * (residual / (1 - h))
    max_change = np.max(np.abs(changes), axis=1)
    scale = max(float(np.max(np.abs(y))), np.finfo(float).tiny)
    cooks_max = cooks_count = None
    if np.max(np.abs(residual)) / scale > 100 * np.finfo(float).eps:
        cooks = ((residual / (1 - h)) ** 2) * h / (p * mse)
        if not np.isfinite(cooks).all():
            raise ValueError("Nonfinite influence diagnostic")
        cooks_max = float(cooks.max())
        cooks_count = int(np.sum(cooks > 4 / n))
    if not np.isfinite(mse) or not np.isfinite(max_change).all():
        raise ValueError("Nonfinite influence diagnostic")
    return InfluenceSummary(n, fit.residual_df, float(np.sqrt(mse)),
                            float(h.max()), cooks_max, tuple(map(float, max_change)),
                            int(np.sum(h > 2 * p / n)), cooks_count)
