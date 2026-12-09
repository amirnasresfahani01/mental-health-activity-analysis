"""Participant-label randomization test for artificial feature vectors only."""
from dataclasses import dataclass
from random import Random
from src.synthetic_cross_validation import evaluate_cross_validation


@dataclass(frozen=True, slots=True)
class LabelPermutationResult:
    folds: int
    split_seed: int
    permutation_seed: int
    observed_auc: float
    null_auc: tuple[float, ...]
    exceedances: int
    p_value: float


def evaluate_label_permutation(rows, *, repeats=199, folds=5,
                               split_seed=42, permutation_seed=2027):
    """Refit the entire stratified CV pipeline under each shuffled assignment.

    The one-sided statistic is pooled out-of-fold ROC AUC. Validity requires
    exchangeable participant labels under the null. No human data intended.
    """
    if type(repeats) is not int or not 1 <= repeats <= 999:
        raise ValueError("Expected 1 to 999 permutations")
    if type(permutation_seed) is not int:
        raise ValueError("Expected integer permutation seed")
    records = tuple(sorted(rows, key=lambda row: row[0]))
    def statistic(sample):
        return evaluate_cross_validation(
            sample, folds=folds, seed=split_seed
        ).logistic_probability.roc_auc

    observed = statistic(records)
    labels = [label for _, label, _ in records]
    rng = Random(permutation_seed)
    null = []
    for _ in range(repeats):
        shuffled = labels.copy()
        rng.shuffle(shuffled)
        sample = tuple((identifier, label, features)
                       for (identifier, _, features), label
                       in zip(records, shuffled, strict=True))
        null.append(statistic(sample))
    exceedances = sum(value >= observed for value in null)
    return LabelPermutationResult(folds, split_seed, permutation_seed,
                                  observed, tuple(null), exceedances,
                                  (1 + exceedances) / (1 + repeats))
