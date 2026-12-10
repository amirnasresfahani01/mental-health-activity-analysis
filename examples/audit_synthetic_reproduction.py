"""Recompute artificial experiments and compare with historical CI snapshots."""
from dataclasses import asdict
import json
from math import isclose, isfinite
from pathlib import Path

from examples.synthetic_probability_evaluation import overlapping_rows
from src.synthetic_cross_validation import evaluate_cross_validation
from src.seed_sensitivity import evaluate_seed_sensitivity
from src.label_permutation import evaluate_label_permutation
from src.participant_bootstrap import evaluate_participant_bootstrap
from src.missingness_stress import evaluate_missingness
from src.feature_noise_stress import evaluate_feature_noise
from src.refit_bootstrap import evaluate_refit_bootstrap

DOCS = Path(__file__).resolve().parents[1] / "docs"
TOLERANCE = 1e-12


def compare(actual, expected, path="root"):
    """Fail on structural differences; exact counts, absolute float tolerance."""
    if isinstance(expected, dict):
        if not isinstance(actual, dict) or actual.keys() != expected.keys():
            raise ValueError(f"{path}: different keys")
        return max((compare(actual[k], v, f"{path}.{k}")
                    for k, v in expected.items()), default=0.)
    if isinstance(expected, list):
        if not isinstance(actual, (tuple, list)) or len(actual) != len(expected):
            raise ValueError(f"{path}: different sequence length")
        return max((compare(a, b, f"{path}[{i}]")
                    for i, (a, b) in enumerate(zip(actual, expected, strict=True))),
                   default=0.)
    if type(expected) in (float, int):
        if type(actual) not in (float, int) or not isfinite(actual):
            raise ValueError(f"{path}: invalid number")
        # Integral snapshot fields are exact, even if serialized as floats.
        if expected == int(expected):
            if actual != expected:
                raise ValueError(f"{path}: integer mismatch")
        elif not isclose(actual, expected, rel_tol=0., abs_tol=TOLERANCE):
            raise ValueError(f"{path}: numeric mismatch")
        return abs(actual - expected)
    if type(actual) is not type(expected) or actual != expected:
        raise ValueError(f"{path}: value mismatch")
    return 0.


def load(name):
    return json.loads((DOCS / name).read_text(encoding="utf-8"))


def audit(*, emit_evidence=False):
    rows = overlapping_rows()
    full_baseline = asdict(evaluate_cross_validation(
        rows, include_synthetic_curves=True, include_synthetic_coefficients=True,
        include_synthetic_permutations=True))
    baseline = full_baseline
    old = load("verified-synthetic-ml.json")
    # Historical baseline predates optional curves and explanation fields.
    baseline = {k: v for k, v in baseline.items() if k not in
                ("logistic_curves", "coefficient_stability", "permutation_importance")}
    seed = asdict(evaluate_seed_sensitivity(rows))
    perm = asdict(evaluate_label_permutation(rows))
    conditional = asdict(evaluate_participant_bootstrap(rows))
    missing = {"folds": 5, "mask_seed": 2029, "split_seed": 42,
               "missingness_stress": [asdict(r) for r in evaluate_missingness(rows)]}
    noise = {"folds": 5, "noise_seed": 2030, "split_seed": 42,
             "feature_noise": [asdict(r) for r in evaluate_feature_noise(rows)]}
    refit = asdict(evaluate_refit_bootstrap(rows))
    robustness = load("verified-model-robustness.json")
    comparisons = (
        ("baseline", baseline, [m["result"] for m in old["measurements"]]),
        ("seed_sensitivity", seed, [m["result"] for m in
                                    load("verified-seed-sensitivity.json")["measurements"]]),
        ("label_permutation", perm, [load("verified-label-permutation.json")]),
        ("conditional_bootstrap", conditional, list(load("verified-participant-bootstrap.json").values())),
        ("missingness", missing, list(robustness["missingness"].values())),
        ("noise", noise, list(robustness["noise"].values())),
        ("refit_bootstrap", refit, list(load("verified-refit-bootstrap.json").values())),
    )
    summary = {"synthetic_reproduction_audit": [
        {"experiment": name, "snapshots": len(snapshots),
         "max_absolute_difference": max(compare(actual, snapshot, name)
                                        for snapshot in snapshots)}
        for name, actual, snapshots in comparisons], "absolute_tolerance": TOLERANCE}
    if emit_evidence:
        for payload in (full_baseline, seed, perm, conditional, missing, noise,
                        {"refit_bootstrap": refit}):
            print(json.dumps(payload, sort_keys=True, allow_nan=False))
    return summary


if __name__ == "__main__":
    print(json.dumps(audit(emit_evidence=True), sort_keys=True, allow_nan=False))
