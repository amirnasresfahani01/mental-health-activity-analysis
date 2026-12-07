"""Independently reproduce the published Depresjon aggregate comparison."""
import argparse
import io
import json
import math
from pathlib import Path, PurePosixPath
from random import Random
from typing import TextIO
from zipfile import ZipFile

import numpy as np
import pandas as pd

from src.archive_inventory import inspect_archive

ARCHIVE_SHA256 = "03efdc9985e498c5f5e935589342c320b2b804c6f2e165e254d58bb5ecc4a668"
RULES = {
    "primary_complete_days": (1440, 1),
    "sensitivity_90_percent_interior": (1296, 1),
    "sensitivity_seven_complete_days": (1440, 7),
}
COHORTS = {"condition": 23, "control": 32}


def daily_totals(stream: TextIO) -> pd.DataFrame:
    """Validate a recording and summarize it with pandas, one recording at a time."""
    frame = pd.read_csv(stream, dtype=str, keep_default_na=False, skip_blank_lines=False)
    if (frame.empty or not isinstance(frame.index, pd.RangeIndex)
            or tuple(frame.columns) != ("timestamp", "date", "activity")):
        raise ValueError("Unexpected recording shape")
    if not frame["timestamp"].str.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:00").all():
        raise ValueError("Invalid minute timestamp")
    stamp = pd.to_datetime(frame["timestamp"], format="%Y-%m-%d %H:%M:%S")
    if (not stamp.is_monotonic_increasing or not stamp.is_unique
            or not stamp.dt.strftime("%Y-%m-%d").eq(frame["date"]).all()):
        raise ValueError("Invalid timestamp sequence or date")
    if not frame["activity"].str.fullmatch(r"[0-9]+").all():
        raise ValueError("Invalid activity count")
    activity = frame["activity"].astype("int64")
    if int(activity.max()) * len(frame) > np.iinfo(np.int64).max:
        raise ValueError("Activity values exceed safe integer aggregation range")

    # A Sunday in March on or after the 25th is the last Sunday of March.
    clock = (stamp.dt.month.eq(3) & stamp.dt.day.ge(25) & stamp.dt.day_of_week.eq(6)
             & stamp.dt.hour.eq(3) & stamp.dt.minute.eq(0)
             & stamp.diff().eq(pd.Timedelta(minutes=61)))
    return (pd.DataFrame({"date": frame["date"], "activity": activity, "clock": clock})
            .groupby("date", sort=True)
            .agg(minutes=("activity", "size"), total=("activity", "sum"), flagged=("clock", "any")))


def retained_summary(days: pd.DataFrame, threshold: int, minimum_days: int):
    interior = np.arange(len(days))
    complete = days["minutes"].eq(1440)
    partial = (interior > 0) & (interior < len(days) - 1) & days["minutes"].ge(threshold)
    kept = days.loc[(complete | partial) & ~days["flagged"]]
    if len(kept) < minimum_days:
        return None
    minutes = int(kept["minutes"].sum())
    return float(int(kept["total"].sum()) / minutes), len(kept), minutes


def _member_index(source):
    members = {}
    scores = []
    for item in source.infolist():
        path = PurePosixPath(item.filename.lower())
        if item.is_dir() or path.suffix != ".csv":
            continue
        if path.name == "scores.csv":
            scores.append(item)
        elif path.parent.name in COHORTS and path.stem.startswith(path.parent.name + "_"):
            if path.stem in members:
                raise ValueError("Duplicate recording identifier")
            members[path.stem] = (path.parent.name, item)
        else:
            raise ValueError("Unexpected CSV category")
    if len(scores) != 1 or any(
        sum(group == key for group, _ in members.values()) != n for key, n in COHORTS.items()
    ):
        raise ValueError("Unexpected cohort layout")
    with source.open(scores[0]) as stream:
        metadata = pd.read_csv(stream, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    if "number" not in metadata or not isinstance(metadata.index, pd.RangeIndex):
        raise ValueError("Missing or malformed metadata identifier column")
    ids = metadata["number"].str.strip().str.lower()
    if not ids.is_unique or set(ids) != set(members):
        raise ValueError("Recording metadata linkage failed")
    return members


def compare(cohorts, received):
    values = {key: sorted(row[0] for row in rows) for key, rows in cohorts.items()}
    result = {}
    for key, rows in cohorts.items():
        numbers = values[key]
        result[key] = {
            "received": received[key], "included": len(numbers), "excluded": received[key] - len(numbers),
            "mean": float(np.mean(numbers)) if numbers else None,
            "sample_sd": float(np.std(numbers, ddof=1)) if len(numbers) > 1 else None,
        }
    x, y = values["condition"], values["control"]
    difference = result["condition"]["mean"] - result["control"]["mean"] if x and y else None
    g, interval, replicates = None, None, 0
    if len(x) >= 2 and len(y) >= 2:
        df = len(x) + len(y) - 2
        a, b = result["condition"]["sample_sd"], result["control"]["sample_sd"]
        pooled = math.sqrt(((len(x) - 1) * a ** 2 + (len(y) - 1) * b ** 2) / df)
        if pooled:
            j = math.exp(math.lgamma(df / 2) - math.lgamma((df - 1) / 2)) / math.sqrt(df / 2)
            g = j * difference / pooled
    if min(len(x), len(y)) >= 10 and (result["condition"]["sample_sd"] or result["control"]["sample_sd"]):
        rng = Random(2026)
        replicates = 10000
        diffs = [math.fsum(rng.choices(x, k=len(x))) / len(x)
                 - math.fsum(rng.choices(y, k=len(y))) / len(y) for _ in range(replicates)]
        interval = np.quantile(diffs, [.025, .975], method="linear").tolist()
    result.update(mean_difference=difference, hedges_g=g, bootstrap_ci_95=interval,
                  bootstrap_replicates=replicates, seed=2026)
    result["coverage"] = {key: {"days": sum(row[1] for row in rows), "minutes": sum(row[2] for row in rows)}
                          for key, rows in cohorts.items()}
    return result


def reproduce(archive: Path):
    inspect_archive(archive, expected_sha256=ARCHIVE_SHA256)
    outcomes = {rule: {key: [] for key in COHORTS} for rule in RULES}
    flagged = 0
    with ZipFile(archive) as source:
        for group, member in _member_index(source).values():
            with io.TextIOWrapper(source.open(member), encoding="utf-8-sig", newline="") as stream:
                days = daily_totals(stream)
            flagged += int(days["flagged"].sum())
            for rule, policy in RULES.items():
                summary = retained_summary(days, *policy)
                if summary is not None:
                    outcomes[rule][group].append(summary)
    return {
        "aggregate_clock_dates_excluded": flagged,
        "analyses": {rule: compare(cohorts, COHORTS) for rule, cohorts in outcomes.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path, help="Verified ZIP in authorized local storage")
    args = parser.parse_args()
    archive = args.archive.resolve()
    if archive.is_relative_to(Path(__file__).resolve().parents[1]):
        parser.exit(2, "Keep the Depresjon archive outside the checkout.\n")
    try:
        result = reproduce(archive)
    except (OSError, ValueError, OverflowError) as error:
        parser.exit(2, f"Reproduction stopped ({type(error).__name__}); check the private input.\n")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
