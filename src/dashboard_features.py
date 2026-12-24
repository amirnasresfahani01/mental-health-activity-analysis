"""Synthetic feature dashboard adapter; no external recording input."""
from dataclasses import dataclass
from math import isfinite

# (field, display label, minimum contiguous days; 0 means all complete days)
FEATURES = (
    ('mean_activity', 'Mean activity', 0),
    ('zero_fraction', 'Observed zero fraction', 0),
    ('m10', 'M10', 0), ('l5', 'L5', 0),
    ('relative_amplitude', 'Relative amplitude', 0),
    ('interdaily_stability', 'Interdaily stability', 2),
    ('intradaily_variability', 'Intradaily variability', 2),
    ('acf_1h', 'ACF (1 hour)', 2), ('acf_24h', 'ACF (24 hours)', 2),
    ('dominant_period_hours', 'Dominant period (hours)', 3),
    ('daily_bin_power_fraction', 'Daily-bin power fraction', 3),
)

@dataclass(frozen=True)
class FeatureCell:
    label: str
    value: float | None
    status: str


def describe_features(result):
    """Keep undefined values distinct from measured zeros; enforce eligibility."""
    if not 0 <= result.contiguous_complete_days <= result.complete_days <= result.observed_days:
        raise ValueError('Inconsistent day counts')
    cells = []
    for field, label, minimum in FEATURES:
        eligible = (result.contiguous_complete_days >= minimum if minimum else result.complete_days >= 1)
        value = getattr(result, field)
        if value is not None and (not eligible or not isfinite(value)):
            raise ValueError(f'Invalid feature: {field}')
        status = 'Available' if value is not None else ('Undefined' if eligible else 'Insufficient complete days')
        cells.append(FeatureCell(label, value, status))
    return tuple(cells)


def build_feature_demo():
    """Reuse the pinned upstream single-pass extractor on fixed artificial recordings."""
    from src.dashboard_data import _recording, PARTICIPANTS
    from src.single_pass_features import extract_features_single_pass
    from src.integrated_features import extract_features
    results = {}
    for index in range(PARTICIPANTS):
        result = extract_features_single_pass(_recording(index))
        reference = extract_features(_recording(index))
        from dataclasses import fields
        from math import isclose
        for field in fields(result):
            a, b = getattr(result, field.name), getattr(reference, field.name)
            if a is None or b is None:
                equal = a is b
            elif isinstance(a, int) and isinstance(b, int):
                equal = a == b
            else:
                equal = isclose(a, b, rel_tol=1e-10, abs_tol=1e-12)
            if not equal:
                raise RuntimeError(f'Reference parity failed: {field.name}')
        describe_features(result)
        results[f'SYN-{index+1:03d}'] = result
    return results
