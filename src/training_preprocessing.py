"""Training-only preprocessing for synthetic participant-level feature vectors."""
from dataclasses import dataclass
from math import isfinite
from numbers import Real
from statistics import median, mean, pstdev
from typing import Iterable

from src.integrated_features import SyntheticFeatures
from src.participant_split import ParticipantSplit

# Coverage fields, identifiers and labels are intentionally excluded.
FEATURE_NAMES = (
    "mean_activity", "zero_fraction", "m10", "l5", "relative_amplitude",
    "interdaily_stability", "intradaily_variability", "acf_1h", "acf_24h",
    "dominant_period_hours", "daily_bin_power_fraction",
)


def _values(features):
    if not isinstance(features, SyntheticFeatures):
        raise ValueError("Expected SyntheticFeatures")
    values = tuple(getattr(features, name) for name in FEATURE_NAMES)
    if any(v is not None and (isinstance(v, bool) or not isinstance(v, Real)
                              or not isfinite(v)) for v in values):
        raise ValueError("Expected finite numeric features or None")
    return values


@dataclass(frozen=True, slots=True)
class TrainingPreprocessor:
    names: tuple[str, ...]
    medians: tuple[float, ...]
    centers: tuple[float, ...]
    scales: tuple[float, ...]

    def transform(self, features: SyntheticFeatures) -> tuple[float, ...]:
        values = _values(features)
        result = tuple(((values[FEATURE_NAMES.index(name)] if values[FEATURE_NAMES.index(name)] is not None
                         else fill) - center) / scale
                       for name, fill, center, scale in zip(
                           self.names, self.medians, self.centers, self.scales))
        if not all(isfinite(v) for v in result):
            raise ValueError("Nonfinite transformed feature")
        return result


def fit_preprocessor(rows: Iterable[tuple[str, SyntheticFeatures]],
                     split: ParticipantSplit) -> TrainingPreprocessor:
    """Fit on exactly one feature vector per training ID.

    Test IDs and unknown IDs are rejected, not silently filtered. Drop
    columns entirely missing in training; median-impute remaining columns,
    then use training population standard deviations (constant scale = 1).
    This is a synthetic prototype, not a frozen clinical protocol.
    """
    allowed = set(split.train)
    held_out = set(split.test)
    if not allowed or not held_out or allowed & held_out:
        raise ValueError("Expected nonempty disjoint train and test IDs")
    seen = set()
    matrix = []
    for identifier, features in rows:
        if identifier not in allowed or identifier in seen:
            raise ValueError("Expected unique training IDs only")
        seen.add(identifier)
        matrix.append(_values(features))
    if seen != allowed:
        raise ValueError("Missing training participants")
    names, medians, centers, scales = [], [], [], []
    for name, column in zip(FEATURE_NAMES, zip(*matrix)):
        observed = [v for v in column if v is not None]
        if not observed:
            continue
        fill = float(median(observed))
        imputed = [fill if v is None else v for v in column]
        center, scale = float(mean(imputed)), float(pstdev(imputed)) or 1.0
        if not all(isfinite(v) for v in (fill, center, scale)):
            raise ValueError("Nonfinite fitted parameter")
        names.append(name)
        medians.append(fill)
        centers.append(center)
        scales.append(scale)
    if not names:
        raise ValueError("No observed training features")
    return TrainingPreprocessor(tuple(names), tuple(medians), tuple(centers), tuple(scales))
