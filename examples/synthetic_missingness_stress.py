"""Run the prespecified artificial validation missingness stress test."""
from dataclasses import asdict
import json
from examples.synthetic_probability_evaluation import overlapping_rows
from src.missingness_stress import evaluate_missingness

if __name__ == "__main__":
    print(json.dumps({"split_seed": 42, "mask_seed": 2029,
                      "folds": 5, "missingness_stress": [
                          asdict(r) for r in evaluate_missingness(overlapping_rows())]},
                     sort_keys=True, allow_nan=False))
