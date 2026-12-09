"""Run the prespecified conditional bootstrap on fabricated participants."""
from dataclasses import asdict
import json
from examples.synthetic_probability_evaluation import overlapping_rows
from src.participant_bootstrap import evaluate_participant_bootstrap

if __name__ == "__main__":
    print(json.dumps(asdict(evaluate_participant_bootstrap(overlapping_rows())),
                     allow_nan=False, sort_keys=True))
