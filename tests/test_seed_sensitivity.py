import importlib.util
import unittest
from unittest.mock import patch
from src.seed_sensitivity import evaluate_seed_sensitivity
from src.synthetic_cross_validation import evaluate_cross_validation
from examples.synthetic_probability_evaluation import overlapping_rows


class SeedSensitivityTests(unittest.TestCase):
    def test_invalid_seeds(self):
        for seeds in ((), (1,), (1, 1), (True, 2), (1.0, 2), range(101)):
            with self.assertRaises(ValueError):
                evaluate_seed_sensitivity([], seeds=seeds)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
    def test_all_prespecified_runs(self):
        rows = overlapping_rows()
        result = evaluate_seed_sensitivity(iter(rows))
        self.assertEqual(tuple(r.seed for r in result.runs), tuple(range(42, 52)))
        self.assertEqual(result.folds, 5)
        self.assertEqual(result.runs[0].accuracy, .575)
        for r in result.runs:
            self.assertEqual(r.majority_accuracy, .5)
            self.assertEqual(r.prevalence_brier, .25)
        for s in result.spread:
            self.assertLessEqual(s.minimum, s.mean)
            self.assertLessEqual(s.mean, s.maximum)
            self.assertGreaterEqual(s.population_sd, 0)
        self.assertEqual(result, evaluate_seed_sensitivity(reversed(rows)))

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
    def test_independent_pipeline_calls(self):
        rows = overlapping_rows()
        with patch("src.seed_sensitivity.evaluate_cross_validation",
                   wraps=evaluate_cross_validation) as mock:
            r = evaluate_seed_sensitivity(rows, seeds=(42, 43))
        self.assertEqual(mock.call_count, 2)
        self.assertEqual([c.kwargs["seed"] for c in mock.call_args_list], [42, 43])
        a = evaluate_cross_validation(rows, seed=43)
        self.assertEqual(r.runs[1].roc_auc, a.logistic_probability.roc_auc)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
    def test_spread_arithmetic(self):
        r = evaluate_seed_sensitivity(overlapping_rows(), seeds=(42, 43))
        a, b = (s.accuracy for s in r.runs)
        m = next(s for s in r.spread if s.metric == "accuracy")
        self.assertAlmostEqual(m.mean, (a+b)/2)
        self.assertAlmostEqual(m.population_sd, abs(a-b)/2)
        self.assertEqual((m.minimum, m.maximum), (min(a,b), max(a,b)))
