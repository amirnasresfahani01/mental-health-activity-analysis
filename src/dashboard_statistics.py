"""Synthetic participant-level exploratory contrasts; no clinical inference."""
from dataclasses import dataclass
from math import exp, lgamma, log, sqrt, isfinite
from statistics import mean, stdev
from random import Random
from numbers import Real

@dataclass(frozen=True)
class Contrast:
    counts: tuple
    means: tuple
    sds: tuple
    difference: float | None
    hedges_g: float | None
    interval: tuple | None
    replicates: int
    reason: str


def compare(rows, *, replicates=2000, seed=2026):
    """Rows: unique synthetic ID, Pattern A/B, finite feature or None.

    Direction B minus A. Percentile CI for raw mean difference only.
    Guard follows upstream group_comparison (>=10 eligible per group).
    """
    if type(replicates) is not int or not 1000 <= replicates <= 100000 or type(seed) is not int:
        raise ValueError('Invalid resampling configuration')
    groups = {'Pattern A': [], 'Pattern B': []}
    received = dict.fromkeys(groups, 0)
    seen = set()
    for identifier, cohort, value in rows:
        if not isinstance(identifier, str) or not identifier.startswith('SYN-') or identifier in seen or cohort not in groups:
            raise ValueError('Invalid or duplicate synthetic participant')
        seen.add(identifier)
        received[cohort] += 1
        if value is not None:
            if isinstance(value, bool) or not isinstance(value, Real) or not isfinite(value):
                raise ValueError('Invalid feature value')
            groups[cohort].append(float(value))
    a,b = (sorted(v) for v in groups.values())
    counts = tuple((received[k], len(v), received[k]-len(v)) for k,v in groups.items())
    means = tuple(mean(v) if v else None for v in (a,b))
    sds = tuple(stdev(v) if len(v)>1 else None for v in (a,b))
    diff = means[1]-means[0] if a and b else None
    g = ci = None
    if min(len(a),len(b))>=2:
        df=len(a)+len(b)-2
        pooled=sqrt(((len(a)-1)*sds[0]**2+(len(b)-1)*sds[1]**2)/df)
        if pooled:
            h=df/2
            g=exp(lgamma(h)-.5*log(h)-lgamma(h-.5))*diff/pooled
    performed=0
    if min(len(a),len(b))<10:
        reason='CI omitted: fewer than 10 eligible participants per group.'
    elif sds==(0,0):
        reason='CI omitted: both groups constant.'
    else:
        rng=Random(seed)
        draws=sorted(mean(rng.choices(b,k=len(b)))-mean(rng.choices(a,k=len(a))) for _ in range(replicates))
        def q(p):
            i=p*(len(draws)-1); j=int(i)
            return draws[j]+(i-j)*(draws[min(j+1,len(draws)-1)]-draws[j])
        ci=(q(.025),q(.975)); performed=replicates
        reason='Approximate percentile interval; exploratory only.'
    return Contrast(counts,means,sds,diff,g,ci,performed,reason)


def bootstrap_fixture():
    """Separate artificial teaching fixture, not an enlarged wearable cohort."""
    return [(f'SYN-TEACH-{i:02}', 'Pattern A' if i<20 else 'Pattern B',
             float(i%20)+ (3 if i>=20 else 0)) for i in range(40)]
