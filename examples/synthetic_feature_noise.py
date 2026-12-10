"""Prespecified artificial feature noise experiment."""
from dataclasses import asdict
import json
from examples.synthetic_probability_evaluation import overlapping_rows
from src.feature_noise_stress import evaluate_feature_noise

if __name__ == "__main__":
    print(json.dumps({"split_seed": 42, "noise_seed": 2030, "folds": 5,
                      "feature_noise": [asdict(r) for r in
                                        evaluate_feature_noise(overlapping_rows())]},
                     sort_keys=True, allow_nan=False))
