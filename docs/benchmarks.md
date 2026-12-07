# Synthetic engineering benchmarks — historical measurements

Measured 2026-12-07 (Europe/Berlin), in an isolated Linux x86-64 sandbox, CPython 3.13.5, AMD EPYC 9V74, CPU quota equivalent to four logical CPUs and memory limit 4 GiB. Not measurements on the maintainer's Windows machine or the locked Python 3.12.14 environment. No compute cost estimate. No human data.

## Integer stream

Lazy deterministic generator i % 256; independent analytic reference. Three fresh processes per size; perf_counter includes generation and summation, not setup or reporting. Linux ru_maxrss measures peak whole-process RSS, not incremental algorithm memory.

| Rows | Median seconds | Median rows/s | Max RSS (MiB) | Correctness |
| ---: | ---: | ---: | ---: | --- |
| 1,000,000 | 0.468255 | 2,135,588 | 93.52 | 3/3 |
| 10,000,000 | 4.774040 | 2,094,662 | 93.54 | 3/3 |

Historical source SHA-256: src/activity_summary.py = 7ebd3997875d2c9e9c575b2a9b409b4e61119c729a0c4c18b4273407f98da39d; benchmarks/activity_stream.py = 0d3bfbe8bb8c0f0ce68af9dd0a6e4b4f8f30c02b783b8388438a116722b672fe. No input file.

## On-disk CSV (earlier parser)

Synthetic minute timestamps and integer counts, one absent minute after every 1,000 records. Generation excluded from read/validate/summarize timing. One run per size; immediate read after generation, OS cache not cleared.

| Rows | Input bytes | Read/validate/summarize seconds | Correctness |
| ---: | ---: | ---: | --- |
| 100,000 | 3,457,014 | 0.213626 | Pass |
| 1,000,000 | 34,570,290 | 2.398676 | Pass |

At 1M, 999 absent minute slots detected and peak whole-process RSS 93.77 MiB. These CSV figures apply to the earlier parser, not the current refactored code. Remeasure before making current-version performance claims. Raw environment logs remain private.

## Reproduction (Linux only)

```sh
uv run --no-sync python -B -m benchmarks.activity_stream --rows 1000000
uv run --no-sync python -B -m benchmarks.activity_stream --rows 10000000
uv run --no-sync python -B -m benchmarks.csv_ingestion --rows 1000000
```

Record exact source hashes, environment, independent repetitions, elapsed times, throughput, memory, storage, correctness and cost when available. Do not publish unreviewed output. No 100M benchmark, no cold-disk measurement, and no scientific inference.
