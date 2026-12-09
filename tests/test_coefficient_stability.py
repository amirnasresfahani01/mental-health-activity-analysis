import importlib.util
import unittest
from src.coefficient_stability import summarize_coefficients
from src.synthetic_cross_validation import evaluate_cross_validation
from examples.synthetic_probability_evaluation import overlapping_rows


class CoefficientTests(unittest.TestCase):
    def test_known_summary(self):
        r, = summarize_coefficients([(("mean_activity",), (1,)),
                                      (("mean_activity",), (-1,)),
                                      (("mean_activity",), (0,))])
        self.assertEqual((r.retained_folds, r.positive_folds, r.negative_folds, r.zero_folds),
                         (3, 1, 1, 1))
        self.assertEqual((r.mean, r.minimum, r.maximum), (0, -1, 1))
        self.assertAlmostEqual(r.population_sd, (2/3)**.5)

    def test_missing_and_reordered_features(self):
        a, b = summarize_coefficients([
            (("zero_fraction", "mean_activity"), (2, 1)),
            (("mean_activity",), (3,))])
        self.assertEqual((a.feature, a.mean, a.retained_folds), ("mean_activity", 2, 2))
        self.assertEqual((b.feature, b.mean, b.retained_folds), ("zero_fraction", 2, 1))
        self.assertEqual(b.population_sd, 0)

    def test_invalid(self):
        for rows in ([], [(("unknown",), (1,))],
                     [(("mean_activity",), ())],
                     [(("mean_activity",), (float("nan"),))],
                     [(("mean_activity", "mean_activity"), (1, 2))]):
            with self.assertRaises(ValueError):
                summarize_coefficients(rows)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
    def test_synthetic_integration(self):
        rows = overlapping_rows()
        default = evaluate_cross_validation(rows)
        self.assertIsNone(default.coefficient_stability)
        r = evaluate_cross_validation(rows, include_synthetic_coefficients=True)
        self.assertEqual(r.pooled_logistic, default.pooled_logistic)
        self.assertEqual(tuple(s.feature for s in r.coefficient_stability),
                         ("mean_activity", "zero_fraction"))
        for s in r.coefficient_stability:
            self.assertEqual(s.retained_folds, 5)
            self.assertEqual(s.positive_folds+s.negative_folds+s.zero_folds, 5)
