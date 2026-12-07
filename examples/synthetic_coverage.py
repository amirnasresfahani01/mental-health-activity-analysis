"""Compare candidate coverage rules on deterministic synthetic recordings."""
from io import StringIO
import json

from examples.synthetic_comparison import recording
from src.participant_summary import summarize_coverage_sensitivity, summarize_participant


def main():
    stream = recording(20, days=8)
    header, *rows = stream.getvalue().splitlines(keepends=True)
    # Omit 144 minutes within an interior day; their activity is unknown.
    gap_start = 3 * 1440 + 500
    kept_rows = rows[:gap_start] + rows[gap_start + 144:]

    def source():
        return StringIO(header + "".join(kept_rows))

    cases = {
        "complete_days": summarize_participant(source()),
        "interior_days_at_90_percent": summarize_coverage_sensitivity(source()),
        "minimum_seven_complete_days": summarize_participant(source(), minimum_complete_days=7),
    }
    print(json.dumps({
        "data_kind": "synthetic_only",
        "rules": {name: {"minutes_retained": summary.included_minutes,
                         "eligible": summary.mean_activity is not None}
                  for name, summary in cases.items()},
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
