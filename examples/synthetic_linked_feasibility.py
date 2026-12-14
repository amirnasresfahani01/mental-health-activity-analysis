"""Fabricated end-to-end feasibility scenarios; no external inputs."""
from datetime import datetime, timedelta
from io import StringIO
import json

from src.linked_feasibility import assess_linked_feasibility
from src.metadata_audit import FieldPolicy


def projection(days):
    start = datetime(2030, 1, 1)
    lines = ["timestamp,date"]
    for day, minutes in days:
        for i in range(minutes):
            stamp = start + timedelta(days=day, minutes=i)
            lines.append(f"{stamp.isoformat(sep=' ')},{stamp.date().isoformat()}")
    return StringIO("\n".join(lines) + "\n")


def run_scenario(name, *, reverse=False):
    if name not in ("balanced", "missing_metadata", "no_overlap",
                    "sparse", "rank_deficient", "calendar_gap", "missing_cohort"):
        raise ValueError("Unknown fabricated scenario")
    membership = {}
    rows = []
    recordings = []
    for group in ("condition", "control"):
        for i in range(8):
            key = f"invented-{group}-{i}"
            age = "A" if i < 4 else "B"
            gender = "X" if i % 4 < 2 else "Y"
            if name == "missing_metadata" and group == "condition" and i < 4:
                age = ""
            if name == "no_overlap":
                age = "A" if group == "condition" else "B"
            if name == "rank_deficient":
                gender = "X" if age == "A" else "Y"
            days = [(0, 1440), (1, 1440)]
            if name == "calendar_gap":
                days = [(0, 1440), (2, 1440)]
            if name == "missing_cohort" and group == "condition":
                days = [(0, 1)]
            membership[key] = group
            rows.append({"number": key, "age": age, "gender": gender})
            recordings.append((key, projection(days)))
    if reverse:
        rows.reverse()
        recordings.reverse()
        membership = dict(reversed(list(membership.items())))
    result = assess_linked_feasibility(
        recordings, rows, membership=membership,
        policies={"age": FieldPolicy(frozenset({"A", "B"}), frozenset({""})),
                  "gender": FieldPolicy(frozenset({"X", "Y"}), frozenset({""}))},
        references={"age": "A", "gender": "X"}, window_days=2,
        minimum_per_group=5, minimum_residual_df=4,
        minimum_per_shared_stratum=3 if name == "sparse" else 2)
    return result


def run_demo():
    names = ("balanced", "missing_metadata", "no_overlap", "sparse",
             "rank_deficient", "calendar_gap", "missing_cohort")
    return {"classification": "fabricated_feasibility_demo",
            "scenarios": {name: run_scenario(name) for name in names}}


if __name__ == "__main__":
    print(json.dumps(run_demo(), sort_keys=True))
