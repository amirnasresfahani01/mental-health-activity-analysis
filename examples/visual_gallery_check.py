"""Verify the published synthetic visual gallery against feature implementations."""
import io
import json
from datetime import datetime, timedelta
from dataclasses import asdict
from src.hourly_features import extract_hourly_features
from src.rest_activity import summarize_amplitude
from src.activity_stability import extract_stability


def run_demo():
    results = {}
    for name, profile in (
        ("Repeated daily pattern", [200 if 8 <= h < 18 else 20 for h in range(24)]),
        ("Alternating hourly pattern", [200 if h % 2 else 20 for h in range(24)]),
    ):
        start = datetime(2024, 1, 1)
        stream = io.StringIO("timestamp,date,activity\n")
        stream.seek(0, 2)
        for i in range(4320):
            t = start + timedelta(minutes=i)
            stream.write(f"{t:%Y-%m-%d %H:%M:%S},{t:%Y-%m-%d},{profile[t.hour]}\n")
        stream.seek(0)
        hourly = extract_hourly_features(stream)
        stream.seek(0)
        stability = extract_stability(stream)
        results[name] = dict(amplitude=asdict(summarize_amplitude(hourly.hourly_mean)),
                             stability=asdict(stability), profile=hourly.hourly_mean)
    return results


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2, allow_nan=False))
