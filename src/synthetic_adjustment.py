"""Integrated synthetic demonstration; no archive or human-data entry point."""
from dataclasses import asdict
from statistics import mean

from src.metadata_audit import FieldPolicy
from src.design_feasibility import assess_design


def run_demo():
    from src.adjusted_regression import fit_hc3
    from src.influence_diagnostics import summarize_influence

    rows, membership, outcomes = [], {}, {}
    # Deliberately unequal age-category distributions with full joint overlap.
    # Known additive effects: condition -20, age B +40, gender B +10.
    for group in ("control", "condition"):
        for age in ("A", "B"):
            for gender in ("A", "B"):
                repeats = 6 if (age == "B") == (group == "condition") else 3
                for i in range(repeats):
                    key = f"synthetic-{len(rows)}"
                    rows.append(dict(number=key, age=age, gender=gender))
                    membership[key] = group
                    outcomes[key] = (100 - 20 * (group == "condition")
                                     + 40 * (age == "B") + 10 * (gender == "B")
                                     + 2 * (i - (repeats - 1) / 2))
    # Add a deliberately missing covariate to demonstrate selection accounting.
    key = "synthetic-missing"
    rows.append(dict(number=key, age="", gender="A"))
    membership[key] = "condition"
    outcomes[key] = 60.0
    fields = ("age", "gender")
    policies = {f: FieldPolicy(frozenset({"A", "B"}), frozenset({""}))
                for f in fields}
    screen = assess_design(rows, membership=membership, policies=policies,
                           references={f: "A" for f in fields})
    if not screen["passes_screening"]:
        raise ValueError("Synthetic design failed feasibility screen")
    complete = [r for r in rows if all(r[f] in policies[f].allowed for f in fields)]

    def contrast(records):
        return (mean(outcomes[r["number"]] for r in records
                     if membership[r["number"]] == "condition")
                - mean(outcomes[r["number"]] for r in records
                       if membership[r["number"]] == "control"))

    x = [[1, int(membership[r["number"]] == "condition"),
          int(r["age"] == "B"), int(r["gender"] == "B")] for r in complete]
    y = [outcomes[r["number"]] for r in complete]
    if len(x) != sum(screen["complete_cases"].values()):
        raise ValueError("Complete-case design does not match screening")
    fit = fit_hc3(x, y)
    influence = summarize_influence(x, y)
    return {
        "data_kind": "synthetic_only",
        "coefficient_order": ["intercept", "condition", "age_B", "gender_B"],
        "screen": screen,
        "unadjusted_all": contrast(rows),
        "unadjusted_complete_cases": contrast(complete),
        "adjusted": asdict(fit),
        "influence": asdict(influence),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_demo(), indent=2, allow_nan=False))
