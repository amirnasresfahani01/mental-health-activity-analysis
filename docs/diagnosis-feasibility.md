# Outcome-blind diagnosis contrast feasibility

This synthetic-tested screen is a component of the draft
[covariate and diagnosis feasibility protocol](covariate-feasibility-protocol.md).
It does not load the human archive, fit a model, establish clinical labels,
or authorize an analysis or disclosure.

The screen accepts one metadata row per linked recording, a verified
condition-only eligibility set, an explicitly reviewed condition FieldPolicy,
a separate control placeholder policy, two distinct prespecified condition
category codes, and an explicit minimum per target (at least two).
It reads only the identifier and afftype fields. It validates every row,
including excluded recordings, and checks exact linkage. Control placeholders
must not overlap valid condition codes; control rows never enter the contrast.
Unknown or ambiguous coding fails closed. Eligible missing and not-applicable
codes are counted separately; eligible not-applicable values block screening.

The two target categories are not pooled with other categories. The returned
private counts reconcile eligible, ineligible, target, other, missing and
inapplicable observations. No participant IDs or literal category codes appear
in the result. Passing the screen means only that the configured support
threshold was met without a flagged applicability issue. Missing labels,
selection bias, uncertainty, confounding and privacy need separate review.
The support minimum is neither a power calculation nor a disclosure rule.
The bootstrap interval guard remains a separate decision. No automatic
category merging, threshold search, or alternative contrast is performed.

All results, including the counts, must remain in approved private storage.
Even a binary pass/fail result can be sensitive. The function always returns
publication_authorized=False; a reviewed disclosure decision is external.
A two-category comparison is only a possible exploratory within-condition
estimand, not a bipolar-specific clinical finding or diagnostic model.
Actual codebook, eligibility, contrast, uncertainty, sample support and
disclosure criteria must be reviewed and frozen before outcomes are examined.
This document does not select them.

Run the invented-code tests from the repository root:

    uv run --no-sync python -B -m unittest discover -s tests -p test_diagnosis_feasibility.py -v

The fixtures are fabricated and do not encode or report actual Depresjon
diagnostic categories or sample sizes.
