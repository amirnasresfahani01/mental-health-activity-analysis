import importlib.util
import unittest
from src.permutation_importance import fold_permutations, summarize_permutations
from src.synthetic_cross_validation import evaluate_cross_validation
from examples.synthetic_probability_evaluation import overlapping_rows


class PermutationTests(unittest.TestCase):
    def test_signal_and_unused_column(self):
        names = ("mean_activity", "zero_fraction")
        matrix = ((-1, 0), (-1, 1), (1, 0), (1, 1))
        args = (names, matrix, (0, 0, 1, 1), (0, 3, 0))
        result = fold_permutations(*args)
        self.assertEqual(result, fold_permutations(*args))
        a, b = summarize_permutations([result])
        self.assertGreater(a.mean_brier_increase, 0)
        self.assertEqual(b.mean_brier_increase, 0)
        self.assertEqual(a.evaluations, 20)

    def test_constant_column(self):
        r = fold_permutations(("mean_activity",), [(1,), (1,)], [0, 1], [0, 2])
        self.assertEqual(r[0][1], (0,)*20)

    def test_missing_and_negative(self):
        a, b = summarize_permutations([
            (("mean_activity", (.1, -.3)), ("zero_fraction", (0, 0))),
            (("mean_activity", (.1, .1)),)])
        self.assertAlmostEqual(a.mean_brier_increase, 0)
        self.assertEqual(a.minimum, -.3)
        self.assertEqual(b.retained_folds, 1)
        self.assertEqual(b.evaluations, 2)

    def test_invalid(self):
        for matrix, labels in (([(0,)], [0]), ([(0,), (1,)], [0]),
                               ([(0,), (float("nan"),)], [0, 1])):
            with self.assertRaises(ValueError):
                fold_permutations(("mean_activity",), matrix, labels, [0, 1])

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
    def test_integration(self):
        rows = overlapping_rows()
        default = evaluate_cross_validation(rows)
        self.assertIsNone(default.permutation_importance)
        r = evaluate_cross_validation(rows, include_synthetic_permutations=True)
        self.assertEqual(r.pooled_logistic, default.pooled_logistic)
        self.assertEqual(r.logistic_probability, default.logistic_probability)
        self.assertEqual(tuple(s.feature for s in r.permutation_importance),
                         ("mean_activity", "zero_fraction"))
        for s in r.permutation_importance:
            self.assertEqual((s.retained_folds, s.evaluations), (5, 100))
