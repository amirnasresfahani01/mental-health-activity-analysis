# HC3 regression numerical prototype

This is a synthetic-only numerical reference kernel, not an approved
human-data analysis. It fits an explicitly supplied full-rank design using
singular value decomposition. HC3 standard errors are obtained by scaling
the residuals by one minus the diagonal of the hat matrix and forming the
sandwich covariance diagonal.

Run the synthetic tests in the locked environment:

    uv run --no-sync python -B -m unittest discover -s tests -p test_adjusted_regression.py -v

The tests compare against a hand-calculated two-group result and a direct
matrix calculation. Rank deficiency, nonfinite inputs, insufficient residual
degrees of freedom and near-unit leverage are rejected. The result includes
maximum leverage and the design condition number, not individual residuals.
These diagnostics do not replace a private influence assessment.

Before applying this kernel to human data, verify metadata, freeze the plan,
complete the outcome-blind feasibility screen, construct the identical
complete-case design and outcome linkage, and independently validate the
implementation. Specify the interval reference distribution and reporting
rules in advance. No confidence intervals, causal claims or real-data
adjusted effects are produced by this prototype. Keep all human-data
intermediate values and outputs in approved local storage.

## Full covariance verification

The kernel also returns the full HC3 coefficient covariance matrix, in the
supplied design column order. Its diagonal agrees with squared HC3 standard
errors; off-diagonal entries are required for variance of linear contrasts.
For a fixed contrast vector c, the variance is c-transpose V c. Synthetic
tests compare the matrix against a hand-calculated two-group reference and
an independent QR-based sandwich calculation, and check row reordering and
outcome rescaling. No confidence interval, hypothesis test or contrast family
is selected here. The covariance matrix is an aggregate numerical diagnostic
but remains private for human inputs. Existing local authorization gates apply.
