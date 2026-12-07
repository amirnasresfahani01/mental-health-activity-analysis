"""Exploratory independent-participant comparison, not clinical inference."""
from collections.abc import Iterable
from dataclasses import dataclass
import math
from numbers import Real
from random import Random
from statistics import mean, stdev

from src.participant_summary import ParticipantSummary


@dataclass(frozen=True, slots=True)
class GroupDescriptives:
    received: int
    included: int
    excluded: int
    mean: float | None
    sample_sd: float | None


@dataclass(frozen=True, slots=True)
class Comparison:
    condition: GroupDescriptives
    control: GroupDescriptives
    mean_difference: float | None
    hedges_g: float | None
    bootstrap_ci_95: tuple[float, float] | None
    bootstrap_replicates: int
    seed: int
    warnings: tuple[str, ...]


def _collect(group: Iterable[tuple[str, ParticipantSummary]], seen: set[str]):
    values = []
    received = 0
    for identifier, summary in group:
        if not isinstance(identifier, str) or not identifier.strip() or identifier != identifier.strip():
            raise ValueError('Participant identifier must be nonempty and canonical')
        if identifier in seen:
            raise ValueError('Duplicate participant identifier across comparison')
        seen.add(identifier)
        received += 1
        value = summary.mean_activity
        if value is not None:
            if isinstance(value, bool) or not isinstance(value, Real) or not math.isfinite(value) or value < 0:
                raise ValueError('Participant mean must be finite and nonnegative')
            values.append(float(value))
    n = len(values)
    return GroupDescriptives(received, n, received - n,
                             mean(values) if n else None,
                             stdev(values) if n >= 2 else None), values


def _quantile(sorted_values, probability):
    """Linear interpolation at p*(n-1); endpoints included."""
    index = probability * (len(sorted_values) - 1)
    low = math.floor(index)
    high = math.ceil(index)
    return sorted_values[low] + (index - low) * (sorted_values[high] - sorted_values[low])


def compare_groups(condition: Iterable[tuple[str, ParticipantSummary]],
                   control: Iterable[tuple[str, ParticipantSummary]], *,
                   replicates: int = 10000, seed: int = 2026) -> Comparison:
    """One observation per eligible participant; direction is condition-control.

    Percentile bootstrap is exploratory; suppress it below 10 eligible people
    per group or when both groups are constant. No p-values or clinical claims.
    Caller must verify cohort linkage, eligibility and independence.
    """
    if type(replicates) is not int or not 1000 <= replicates <= 100000:
        raise ValueError('replicates must be an integer from 1000 to 100000')
    if type(seed) is not int:
        raise ValueError('seed must be an integer')
    seen: set[str] = set()
    a, x = _collect(condition, seen)
    b, y = _collect(control, seen)
    difference = g = interval = None
    performed = 0
    warnings = ['Exploratory unadjusted comparison; no causal or clinical interpretation.']
    if x and y:
        difference = a.mean - b.mean
    else:
        warnings.append('Mean difference undefined: at least one group has no eligible participants.')
    if len(x) >= 2 and len(y) >= 2:
        df = len(x) + len(y) - 2
        pooled = math.hypot(math.sqrt((len(x)-1)/df)*a.sample_sd,
                            math.sqrt((len(y)-1)/df)*b.sample_sd)
        if pooled > 0:
            half_df = df / 2
            correction = math.exp(math.lgamma(half_df) - .5 * math.log(half_df) - math.lgamma(half_df - .5))
            g = correction * (difference / pooled)
        else:
            warnings.append('Hedges g undefined: pooled sample SD is zero.')
    else:
        warnings.append('Hedges g undefined: fewer than two eligible participants in a group.')
    if min(len(x), len(y)) < 10:
        warnings.append('Bootstrap interval omitted: fewer than 10 eligible participants in a group (provisional guard).')
    elif a.sample_sd == 0 and b.sample_sd == 0:
        warnings.append('Bootstrap interval omitted: both observed groups are constant.')
    else:
        rng = Random(seed)
        # Sort to make results invariant to input order for a fixed seed.
        x.sort(); y.sort()
        differences = sorted(mean(rng.choices(x, k=len(x))) - mean(rng.choices(y, k=len(y)))
                             for _ in range(replicates))
        interval = (_quantile(differences, .025), _quantile(differences, .975))
        performed = replicates
        warnings.append('Percentile bootstrap interval is approximate; coverage may be poor in small or skewed samples.')
    return Comparison(a, b, difference, g, interval, performed, seed, tuple(warnings))
