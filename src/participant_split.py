"""Deterministic stratified participant-level splitting for synthetic experiments."""
from collections import defaultdict
from dataclasses import dataclass
from hashlib import sha256
from math import isfinite
from typing import Iterable


@dataclass(frozen=True, slots=True)
class ParticipantSplit:
    train: tuple[str, ...]
    test: tuple[str, ...]


def split_participants(rows: Iterable[tuple[str, int]], *,
                       test_fraction: float = 0.25, seed: int = 42) -> ParticipantSplit:
    """Assign entire participants, not individual recording windows.

    Repeated IDs with consistent binary labels are accepted. Each class must
    contain at least two unique participants. Class-wise test counts use
    nearest integer (half up), bounded to retain both classes in both sets.
    Stable SHA-256 ordering makes membership independent of input row order.
    IDs and split membership are private if applied to real recordings.
    """
    if (isinstance(test_fraction, bool) or not isinstance(test_fraction, (int, float))
            or not isfinite(test_fraction) or not 0 < test_fraction < 1):
        raise ValueError("test_fraction must be strictly between zero and one")
    if type(seed) is not int:
        raise ValueError("seed must be an integer")
    labels = {}
    for identifier, label in rows:
        if not isinstance(identifier, str) or not identifier.strip():
            raise ValueError("Participant ID must be nonempty")
        if type(label) is not int or label not in (0, 1):
            raise ValueError("Expected binary integer labels")
        if identifier in labels and labels[identifier] != label:
            raise ValueError("Conflicting participant labels")
        labels[identifier] = label
    groups = defaultdict(list)
    for identifier, label in labels.items():
        groups[label].append(identifier)
    if any(len(groups[label]) < 2 for label in (0, 1)):
        raise ValueError("At least two unique participants per class required")
    train, test = [], []
    for label in (0, 1):
        ids = sorted(groups[label], key=lambda identifier: (
            sha256(f"{seed}:{identifier}".encode("utf-8")).digest(), identifier))
        count = min(len(ids)-1, max(1, int(len(ids)*test_fraction + 0.5)))
        test.extend(ids[:count])
        train.extend(ids[count:])
    return ParticipantSplit(tuple(sorted(train)), tuple(sorted(test)))
