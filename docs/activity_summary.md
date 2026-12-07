# Streaming activity summary

AI-assisted engineering prototype, synthetic inputs only.

The single-pass summary accepts an iterable of nonnegative integer activity counts and returns count, exact integer total, minimum, maximum, floating-point mean and zero count. Empty input, negative values, booleans, noninteger and missing values are rejected. Zero is observed activity, not missingness or validated sleep. The algorithm retains a fixed number of accumulators (integer storage grows with magnitude); time is linear in observations.

From the repository root:

```python
from src.activity_summary import summarize_activity

summary = summarize_activity([120, 85, 0, 145, 150])
print(summary)
```

Expected synthetic result: count 5, total 500, minimum 0, maximum 150, mean 100.0, zero count 1. This primitive is not a clinical estimator. The integer contract is provisional until the original dataset is checked. Extremely large integers may exceed floating-point range. Run the tests and consult the [benchmark summary](benchmarks.md).
