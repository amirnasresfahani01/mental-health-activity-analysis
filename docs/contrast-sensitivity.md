# Synthetic contrast sensitivity and multiplicity

Two separate numerical references support future analysis-plan review.
Neither loads real recordings, chooses a diagnosis contrast, or authorizes
human-data execution or disclosure.

## Leave-one-participant-out sensitivity

The unadjusted contrast is mean(A) minus mean(B), one mean per participant.
Each eligible person is omitted once, and the contrast is recomputed using
the remaining people. The algorithm uses exact rational arithmetic on the
represented floats, with sums computed once. It requires two or more people
per group. The result includes the full contrast, minimum and maximum
deleted estimates, maximum absolute change, strict sign reversals and zero
deleted estimates. There are no IDs or per-deletion estimates in the return
value. All human-data outputs would still require private handling.

Fabricated example: A = (0, 0, 9), B = (2, 2, 2).
The full difference is +1; six deletions produce a range of -2 to +2.5,
maximum absolute change 3, and one strict sign reversal. This is a
sensitivity diagnostic, not a confidence interval or a deletion rule.
Never remove a person because their removal produces a preferred result.
This is not the regression influence module or leave-one-out prediction.

## Holm multiplicity adjustment

For a fixed family of m valid marginal p-values, sort them ascending,
multiply each by its remaining family size, cap at 1, and take the
cumulative maximum. Restore the original order. This step-down procedure
controls familywise error under arbitrary dependence when the marginal
p-values are valid. It cannot repair invalid tests, selective reporting,
or outcome-dependent family selection. Missing values are rejected, not
silently dropped. Fabricated example: (.04, .01, .03) gives adjusted
values (.06, .03, .06). No alpha or human-data family is selected.

Reference: Holm (1979), A Simple Sequentially Rejective Multiple Test
Procedure, Scandinavian Journal of Statistics 6(2), 65–70.
https://www.jstor.org/stable/4615733

## Verification and limitations

Run from the root of the locked repository:

    uv run --no-sync python -B -m unittest discover -s tests -p test_contrast_sensitivity.py -v
    uv run --no-sync python -B -m unittest discover -s tests -p test_multiplicity.py -v

These are synthetic checks only. The actual estimand, eligibility, family,
missing-test policy, uncertainty and disclosure rules must be frozen before
examining human outcomes. No clinical conclusion or inferential coverage
guarantee follows from the examples.
