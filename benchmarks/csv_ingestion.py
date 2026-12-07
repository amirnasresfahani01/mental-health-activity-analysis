"""Synthetic on-disk CSV benchmark, Linux only; no human data."""
import argparse
from dataclasses import asdict
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path
import platform
import resource
import tempfile
import time
from benchmarks.activity_stream import expected_summary
from src.activity_csv import summarize_csv_file


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rows', type=int, required=True)
    n = p.parse_args().rows
    expected = expected_summary(n)
    start = datetime(2026, 1, 1)
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / 'synthetic.csv'
        t = time.perf_counter()
        with path.open('w', encoding='utf-8', newline='') as f:
            f.write('timestamp,date,activity\n')
            for i in range(n):
                stamp = (start + timedelta(minutes=i + i // 1000)).isoformat(sep=' ')
                f.write(f'{stamp},{stamp[:10]},{i % 256}\n')
        generation = time.perf_counter() - t
        size = path.stat().st_size
        t = time.perf_counter()
        result = summarize_csv_file(path)
        elapsed = time.perf_counter() - t
        gaps = (n - 1) // 1000
        assert result.activity == expected
        assert result.gap_count == result.missing_minute_slots == gaps
    root = Path(__file__).resolve().parents[1]
    print(json.dumps({'dataset':'synthetic minute observations; one skipped minute after every 1000 rows',
        'rows':n, 'file_bytes':size, 'generation_seconds':generation, 'read_validate_summarize_seconds':elapsed,
        'rows_per_second':n/elapsed, 'peak_process_rss_mib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,
        'result':asdict(result), 'correctness':'pass', 'python':platform.python_version(),
        'platform':platform.platform(), 'machine':platform.machine(), 'compute_cost':'unavailable',
        'cache_policy':'immediate read after generation; OS file cache not cleared',
        'source_sha256':{name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in ('src/activity_csv.py','src/activity_summary.py','benchmarks/csv_ingestion.py')}}))

if __name__ == '__main__':
    main()
