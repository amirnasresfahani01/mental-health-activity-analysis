# Synthetic OLS influence diagnostics

The numerical prototype summarizes residual scale (square root of residual
sum of squares divided by residual degrees of freedom), maximum leverage,
Cook's distance, and maximum absolute leave-one-out coefficient changes.
It reuses the HC3 input and rank checks. Cook's distance is omitted for
numerically exact fits. The tests compare the analytic deletion formula
against explicit refits and Cook's distance against a direct calculation.

Run in the locked environment:

    uv run --no-sync python -B -m unittest discover -s tests -p test_influence_diagnostics.py -v

The conventional 2p/n leverage and 4/n Cook's distance thresholds are
screening heuristics, not hypothesis tests, exclusion rules or privacy
guarantees. Influential observations must not be automatically removed.
The function returns aggregate diagnostics, but human-data outputs would
still require private storage and disclosure review.

No human data are used by this prototype. The metadata review and frozen
analysis plan remain prerequisites for any real-data adjusted model.
Confidence intervals require a separately agreed reference distribution.
