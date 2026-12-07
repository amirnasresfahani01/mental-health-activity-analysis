"""Synthetic, single-process Linux benchmark; no input files or human data."""
import argparse
import dataclasses
import hashlib
import json
from pathlib import Path
import platform
import sys
import time
from src.activity_summary import ActivitySummary, summarize_activity


def expected_summary(n: int) -> ActivitySummary:
    if n < 1:
        raise ValueError('rows must be positive')
    cycles, tail = divmod(n, 256)
    total = cycles * (255 * 256 // 2) + tail * (tail - 1) // 2
    return ActivitySummary(n, total, 0, min(n - 1, 255), total / n,
                           cycles + int(tail > 0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rows', required=True, type=int)
    args = parser.parse_args()
    n = args.rows
    expected = expected_summary(n)
    source = Path(__file__).resolve().parents[1] / 'src/activity_summary.py'
    start = time.perf_counter()
    result = summarize_activity(i % 256 for i in range(n))
    elapsed = time.perf_counter() - start
    if result != expected:
        raise AssertionError(f'Unexpected summary: {result!r}')
    if sys.platform != 'linux':
        raise RuntimeError('Peak RSS units are defined here for Linux only')
    import resource
    print(json.dumps({
        'dataset': 'synthetic integers i % 256', 'rows': n,
        'elapsed_seconds': elapsed, 'rows_per_second': n / elapsed,
        'peak_process_rss_mib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
        'result': dataclasses.asdict(result), 'correctness': 'pass',
        'python': platform.python_version(), 'platform': platform.system(),
        'machine': platform.machine(), 'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
        'storage_input_bytes': 0, 'compute_cost': 'not available',
    }))

if __name__ == '__main__':
    main()
