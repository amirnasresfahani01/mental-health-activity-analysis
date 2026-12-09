"""Overlapping synthetic feature fixture; no human recordings."""
from dataclasses import asdict
import json
from src.integrated_features import SyntheticFeatures
from src.synthetic_cross_validation import evaluate_cross_validation


def overlapping_rows():
    return [(f"artificial-{label}-{i}", label,
             SyntheticFeatures(3, 3, 3, 4320,
                               None if i % 7 == 0 else 30 + 8*label + (i*17 % 41),
                               .1 + (i*13 % 19)/100,
                               None, None, None, None, None, None, None, None, None))
            for label in (0, 1) for i in range(40)]


if __name__ == "__main__":
    print(json.dumps(asdict(evaluate_cross_validation(overlapping_rows(), include_synthetic_curves=True, include_synthetic_coefficients=True, include_synthetic_permutations=True)), allow_nan=False, sort_keys=True))
