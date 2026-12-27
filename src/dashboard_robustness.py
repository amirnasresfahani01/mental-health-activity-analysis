"""Synthetic-only sensitivity diagnostics; not a fairness or causal audit."""
from dataclasses import dataclass
from math import isfinite
from src.dashboard_statistics import compare

@dataclass(frozen=True)
class Sensitivity:
    threshold: float
    counts: tuple
    difference: float | None
    hedges_g: float | None
    delta: float | None


def coverage_sweep(rows, thresholds=(0, .85, .90, .95, 1)):
    """Rows: synthetic ID, cohort, feature, scheduled coverage fraction.

    Keep original denominator: excluded participants remain in received counts.
    No imputation. Contrast direction B minus A.
    """
    rows = tuple(rows)
    for _, _, _, coverage in rows:
        if isinstance(coverage, bool) or not isfinite(coverage) or not 0 <= coverage <= 1:
            raise ValueError('Invalid coverage')
    baseline = compare((i,c,v) for i,c,v,_ in rows).difference
    results = []
    for t in thresholds:
        if isinstance(t, bool) or not isfinite(t) or not 0 <= t <= 1:
            raise ValueError('Invalid threshold')
        r = compare((i,c,v if cov >= t else None) for i,c,v,cov in rows)
        results.append(Sensitivity(t,r.counts,r.difference,r.hedges_g,
                                   r.difference-baseline if r.difference is not None and baseline is not None else None))
    return tuple(results)


def leave_one_out(rows):
    """One participant removed per contrast; descriptive influence only."""
    rows = tuple(rows)
    base = compare(rows).difference
    result = []
    for identifier, _, value in rows:
        if value is None:
            continue
        diff = compare(r for r in rows if r[0] != identifier).difference
        result.append((identifier,diff,None if diff is None or base is None else diff-base))
    return tuple(result)


def outlier_stress(rows, multiplier=5):
    """Artificial perturbation of each eligible value separately, not deletion."""
    if isinstance(multiplier,bool) or not isfinite(multiplier) or multiplier < 1:
        raise ValueError('Invalid multiplier')
    rows = tuple(rows)
    base = compare(rows).difference
    return tuple((i, compare((j,c,v*multiplier if j==i else v) for j,c,v in rows).difference)
                 for i,_,value in rows if value is not None), base
