# Outcome-free collinearity diagnostics

The existing categorical feasibility screen checks exact rank, joint overlap,
cell support and residual degrees of freedom. This complementary numerical
kernel accepts an intercept-first design, without an outcome. Predictors are
centered and scaled to unit Euclidean norm. SVD gives numerical predictor rank
and the standardized condition number; inverse correlation diagonal entries
give predictor-level variance inflation factors (VIFs). The intercept is
excluded. Rank-deficient designs return unavailable condition number and VIFs.

VIFs correspond to individual encoded columns, not generalized factor-level
VIFs. No threshold, automatic covariate removal or clinical inference is
implemented. A full-rank design can still be poorly conditioned. The raw
condition number reported by HC3 is distinct from this standardized measure.
Results are private for human inputs; no human-data execution is authorized.

Synthetic checks: orthogonal, nearly collinear, singular, rescaled and invalid
designs. Run in the locked environment:

    uv run --no-sync python -B -m unittest discover -s tests -p test_design_collinearity.py -v

This is a numerical complement, not a change to the frozen or proposed
scientific estimand. Integration into an actual local analysis requires review.
