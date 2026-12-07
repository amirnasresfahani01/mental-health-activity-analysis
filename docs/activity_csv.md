# Streaming CSV ingestion and quality control

This is a strict, provisional contract for synthetic single-recording CSV files, not a verified Depresjon schema.

- Exact header: timestamp,date,activity. UTF-8 files (optional BOM) are accepted.
- Timestamp: naive YYYY-MM-DD HH:MM:SS with seconds equal to zero; date must match the timestamp.
- Timestamps must be unique and strictly increasing. Activity must be a nonnegative integer written as decimal digits.
- Invalid, missing, duplicate, out-of-order and malformed rows reject the entire recording; no sorting, imputation or silent row deletion is done.
- Report absent minute slots between observed timestamps and the number of gaps. Zero activity is valid. Missingness before or after the observed span is unknown.

```python
from pathlib import Path
from src.activity_csv import summarize_csv_file

summary = summarize_csv_file(Path("data/raw/synthetic.csv"))
```

The iterator must be exhausted before accepting results. The parser does not resolve timezones, DST, nonwear or device clock resets. It has not been hardened against arbitrary hostile input. Do not publish real recordings or row-level results. Validate source, permissions and schema before real-data use.

Historical CSV benchmark results are in [benchmarks.md](benchmarks.md); the parser has since been refactored and must be remeasured.
