"""Run the candidate pipeline end-to-end using only deterministic synthetic data."""
from dataclasses import asdict
from datetime import datetime, timedelta
import io
import json
from src.participant_summary import summarize_participant
from src.group_comparison import compare_groups


def recording(value: int, days: int = 1):
    origin = datetime(2026, 1, 1)
    stream = io.StringIO('timestamp,date,activity\n')
    stream.seek(0, 2)
    for i in range(days * 1440):
        stamp = origin + timedelta(minutes=i)
        stream.write(f'{stamp.isoformat(sep=" ")},{stamp.date()},{value}\n')
    stream.seek(0)
    return stream


def run_demo():
    # The unequal durations do not affect between-person weights.
    a = [(f'synthetic-condition-{i}', summarize_participant(recording(30+i*2, 1+i%2))) for i in range(12)]
    b = [(f'synthetic-control-{i}', summarize_participant(recording(50+i*2, 1+i%3))) for i in range(12)]
    result = compare_groups(a, b)
    assert result.condition.mean == 41 and result.control.mean == 61
    assert result.mean_difference == -20
    return {'data_kind': 'synthetic_only', 'recordings': len(a)+len(b),
            'observed_minutes': sum(s.observed_minutes for _, s in a+b),
            'comparison': asdict(result)}


if __name__ == '__main__':
    print(json.dumps(run_demo(), indent=2, allow_nan=False))
