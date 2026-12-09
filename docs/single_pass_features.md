# Single-pass synthetic feature extraction

The experimental adapter in src/single_pass_features.py validates the minute stream once, accumulates all-complete-day totals and zero counts, and retains hourly totals of the earliest longest complete run. The existing five-pass adapter remains the reference. Both share unchanged feature arithmetic for stability, autocorrelation and FFT.

The output schema and coverage thresholds are unchanged. The new adapter consumes the stream to EOF and supports nonseekable input; the reference rewinds its seekable stream. The hourly-run memory requirement grows with the length of contiguous coverage; it is not constant-memory for arbitrarily long recordings.

Six synthetic tests check exact dataclass equality across coverage and signal fixtures, seeded random values, a single parser invocation, nonseekable input and rejection of empty recordings and late malformed rows. No runtime or memory improvement is claimed without benchmarking.

Run `uv run --no-sync python -B -m unittest discover -s tests -p test_single_pass_features.py -v`. The locked NumPy environment is required. No human recordings are used and the covariate feasibility task remains unchanged.
