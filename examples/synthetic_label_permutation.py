"""Run the prespecified artificial label permutation experiment."""
from dataclasses import asdict
import json
from examples.synthetic_probability_evaluation import overlapping_rows
from src.label_permutation import evaluate_label_permutation


if __name__ == "__main__":
    print(json.dumps(asdict(evaluate_label_permutation(overlapping_rows())),
                     allow_nan=False, sort_keys=True))
