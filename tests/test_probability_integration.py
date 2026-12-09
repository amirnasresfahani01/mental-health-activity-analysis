import importlib.util
import unittest
from examples.synthetic_probability_evaluation import overlapping_rows
from src.synthetic_cross_validation import evaluate_cross_validation


@unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
class ProbabilityIntegrationTests(unittest.TestCase):
    def test_overlapping_fixture(self):
        result = evaluate_cross_validation(overlapping_rows())
        self.assertEqual(result.fold_sizes, (16,)*5)
        self.assertEqual(result.prevalence_probability.roc_auc, .5)
        self.assertEqual(result.prevalence_probability.average_precision, .5)
        self.assertEqual(result.prevalence_probability.brier_score, .25)
        self.assertLess(result.pooled_logistic.accuracy, 1)
        self.assertEqual(sum(b.count for b in result.logistic_probability.calibration), 80)
