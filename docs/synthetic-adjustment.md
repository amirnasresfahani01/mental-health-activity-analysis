# Integrated synthetic adjustment demonstration

Run from the repository root in the locked environment:

    uv run --no-sync python -B -m src.synthetic_adjustment
    uv run --no-sync python -B -m unittest discover -s tests -p test_synthetic_adjustment.py -v

The demonstration constructs invented categorical covariates and outcomes,
checks joint overlap and design rank, accounts for a deliberately missing
covariate, and compares unadjusted contrasts with the adjusted coefficient
on the complete-case design. It then reports HC3 errors and aggregate
influence diagnostics. The expected coefficients are 100, -20, 40 and 10
in the declared column order. These are fixture parameters, not measured
effects in Depresjon.

The example has no archive input, no human-data interface, and no confidence
intervals. Its purpose is integration testing, not scientific inference.
Real metadata coding, eligibility, missingness, overlap, inference choices
and disclosure review remain prerequisites. Do not interpret the artificial
contrast as a causal or clinical result.
