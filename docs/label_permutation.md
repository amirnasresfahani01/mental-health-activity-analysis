# Synthetic label permutation test

This is an engineering validation on fabricated participant vectors, not
evidence about depression. The prespecified statistic is pooled out-of-fold
ROC AUC, with a one-sided upper-tail test, five stratified folds, split seed
42, permutation seed 2027 and 199 random permutations. The same fixed
pipeline is refit for the observed labels and each permutation (1,000 model
fits in total if completed). Stratified folds are recomputed under every
assignment; imputation and scaling remain training-only.

Labels are shuffled across unique participants while preserving class counts
and features. This assumes exchangeability under the null; it is not
appropriate for arbitrary clustered or confounded human labels. Random draws
may repeat assignments. The finite Monte Carlo p-value is
(1 + count(null AUC >= observed AUC)) / (1 + 199), including ties.
Resolution is 0.005. No hyperparameter or seed selection is performed.
The result is not a confidence interval or an external validation.

Run from the locked environment:
```sh
uv run --no-sync python -B -m examples.synthetic_label_permutation
uv run --no-sync python -B -m unittest discover -s tests -v
```

Only synthetic aggregate results may be published. Numerical results are
pending execution and verification. Do not apply this example to human data
or infer clinical utility from its output.
