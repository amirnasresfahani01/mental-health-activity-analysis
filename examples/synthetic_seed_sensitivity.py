"""Prespecified split-sensitivity experiment; no human data."""
from dataclasses import asdict
import json
from examples.synthetic_probability_evaluation import overlapping_rows
from src.seed_sensitivity import evaluate_seed_sensitivity


if __name__ == "__main__":
    print(json.dumps(asdict(evaluate_seed_sensitivity(overlapping_rows())),
                     allow_nan=False, sort_keys=True))
