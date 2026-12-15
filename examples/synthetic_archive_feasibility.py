"""End-to-end invented ZIP; no external inputs or local file access."""
from datetime import datetime, timedelta
from io import BytesIO
import hashlib
import json
from zipfile import ZipFile, ZIP_DEFLATED

from src.archive_feasibility import assess_archive
from src.metadata_audit import FieldPolicy


def make_archive(*, gap=False, activity="42", clinical="17",
                 missing_metadata=False, invalid_late=False):
    buffer = BytesIO()
    start = datetime(2030, 1, 1)
    rows = ["number,age,gender,madrs1"]
    with ZipFile(buffer, "w", compression=ZIP_DEFLATED) as archive:
        for group in ("condition", "control"):
            for i in range(8):
                key = f"invented-{group}-{i}"
                age = "A" if i < 4 else "B"
                gender = "X" if i % 4 < 2 else "Y"
                if not (missing_metadata and group == "control" and i == 7):
                    rows.append(f"{key},{age},{gender},{clinical}")
                lines = ["timestamp,date,activity"]
                for day in (0, 2 if gap else 1):
                    for minute in range(1440):
                        stamp = start + timedelta(days=day, minutes=minute)
                        lines.append(f"{stamp.isoformat(sep=' ')},{stamp.date().isoformat()},{activity}")
                if invalid_late and group == "control" and i == 7:
                    lines.append("invalid,date,PRIVATE_SENTINEL")
                archive.writestr(f"fixture/{group}/{key}.csv", "\n".join(lines) + "\n")
        archive.writestr("fixture/scores.csv", "\n".join(rows) + "\n")
    return buffer.getvalue()


def evaluate(data, *, digest=None):
    return assess_archive(
        data, expected_sha256=hashlib.sha256(data).hexdigest() if digest is None else digest,
        root="fixture", expected_header=("number", "age", "gender", "madrs1"),
        policies={"age": FieldPolicy(frozenset({"A", "B"}), frozenset({""})),
                  "gender": FieldPolicy(frozenset({"X", "Y"}), frozenset({""}))},
        references={"age": "A", "gender": "X"}, window_days=2,
        minimum_per_group=5, minimum_residual_df=4, minimum_per_shared_stratum=2)


def run_demo():
    return {"classification": "fabricated_archive_demo",
            "balanced": evaluate(make_archive()),
            "calendar_gap": evaluate(make_archive(gap=True))}


if __name__ == "__main__":
    print(json.dumps(run_demo(), sort_keys=True))
