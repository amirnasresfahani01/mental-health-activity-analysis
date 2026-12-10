"""Prespecified grouped synthetic full-refit bootstrap."""
from dataclasses import asdict
import json
from examples.synthetic_probability_evaluation import overlapping_rows
from src.refit_bootstrap import evaluate_refit_bootstrap

if __name__ == "__main__":
    print(json.dumps({"refit_bootstrap": asdict(
        evaluate_refit_bootstrap(overlapping_rows()))}, sort_keys=True, allow_nan=False))
