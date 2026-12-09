"""Synthetic-only benchmark of reference and single-pass feature extraction."""
import argparse
import hashlib
import json
import os
import platform
import statistics
import subprocess
import tempfile
import time
import tracemalloc
from datetime import datetime, timedelta
from pathlib import Path

from src.integrated_features import extract_features
from src.single_pass_features import extract_features_single_pass


def benchmark(days=30, repeats=3):
    import numpy as np
    if type(days) is not int or not 3 <= days <= 365:
        raise ValueError("days must be an integer from 3 to 365")
    if type(repeats) is not int or not 1 <= repeats <= 10:
        raise ValueError("repeats must be an integer from 1 to 10")
    rows = days * 1440
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "synthetic.csv"
        start = datetime(2024, 1, 1)
        with path.open("w", encoding="utf-8", newline="") as stream:
            stream.write("timestamp,date,activity\n")
            for i in range(rows):
                stamp = start + timedelta(minutes=i)
                value = (i * 17 + i // 60 * 13) % 211
                stream.write(f"{stamp:%Y-%m-%d %H:%M:%S},{stamp:%Y-%m-%d},{value}\n")
        size = path.stat().st_size
        hasher = hashlib.sha256()
        with path.open("rb") as source:
            for block in iter(lambda: source.read(1024 * 1024), b""):
                hasher.update(block)
        digest = hasher.hexdigest()

        def run(extractor):
            with path.open("r", encoding="utf-8", newline="") as stream:
                return extractor(stream)

        methods = {"reference": extract_features, "single_pass": extract_features_single_pass}
        expected = run(extract_features)
        if run(extract_features_single_pass) != expected:
            raise RuntimeError("Feature mismatch in warmup")
        elapsed = {name: [] for name in methods}
        for repeat in range(repeats):
            order = list(methods) if repeat % 2 == 0 else list(reversed(methods))
            for name in order:
                begin = time.perf_counter()
                actual = run(methods[name])
                duration = time.perf_counter() - begin
                if actual != expected:
                    raise RuntimeError("Feature mismatch in timed run")
                elapsed[name].append(duration)
        results = {}
        for name, extractor in methods.items():
            tracemalloc.start()
            try:
                actual = run(extractor)
                _, peak = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()
            if actual != expected:
                raise RuntimeError("Feature mismatch in memory run")
            median = statistics.median(elapsed[name])
            results[name] = dict(seconds=elapsed[name], median_seconds=median,
                                 rows_per_second=rows / median, peak_traced_bytes=peak)
        return dict(synthetic=True, rows=rows, days=days, repeats=repeats,
                    schema=["timestamp", "date", "activity"], csv_bytes=size,
                    csv_sha256=digest, exact_feature_parity=True,
                    platform=platform.system(), machine=platform.machine(),
                    processor=platform.processor(), logical_cpus=os.cpu_count(),
                    python=platform.python_version(), numpy=np.__version__,
                    revision=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
                    cost_usd=None, results=results,
                    speedup=results["reference"]["median_seconds"]/results["single_pass"]["median_seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()
    print(json.dumps(benchmark(args.days, args.repeats), allow_nan=False, sort_keys=True))
