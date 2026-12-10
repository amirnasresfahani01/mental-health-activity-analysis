import importlib.util
import unittest
from unittest.mock import patch
from examples.synthetic_probability_evaluation import overlapping_rows
from src.feature_noise_stress import _perturb, evaluate_feature_noise
from src.synthetic_cross_validation import evaluate_cross_validation
from src.synthetic_logistic import fit_logistic


class FeatureNoiseTests(unittest.TestCase):
    def test_bounds_and_imputed_cells(self):
        for repeat in range(20):
            args = ((1., 2.), (True, False), "x", ("a", "b"))
            zero = _perturb(*args, 0., repeat, 2030)
            small = _perturb(*args, .5, repeat, 2030)
            large = _perturb(*args, 2., repeat, 2030)
            self.assertEqual(zero, (1., 2.))
            self.assertEqual(small[1], 2.)
            self.assertEqual(large[1], 2.)
            self.assertLessEqual(abs(large[0]-1), 2.)
            self.assertAlmostEqual(large[0]-1, 4*(small[0]-1))

    def test_invalid_inputs(self):
        for repeats in (0, True, 101, 2.5):
            with self.assertRaises(ValueError):
                evaluate_feature_noise([], repeats=repeats)
        with self.assertRaises(ValueError):
            evaluate_feature_noise([], noise_seed=True)
        rows = overlapping_rows()
        with self.assertRaises(ValueError):
            evaluate_feature_noise(rows + rows[:1])

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
    def test_baseline_and_fixed_fits(self):
        rows = overlapping_rows()
        with patch("src.feature_noise_stress.fit_logistic", wraps=fit_logistic) as fit:
            result = evaluate_feature_noise(rows, repeats=3)
        self.assertEqual(fit.call_count, 5)
        baseline = evaluate_cross_validation(rows).logistic_probability
        for key in ("roc_auc", "average_precision", "brier_score"):
            self.assertAlmostEqual(getattr(result[0], key), getattr(baseline, key))
        self.assertEqual(result, evaluate_feature_noise(reversed(rows), repeats=3))
        self.assertEqual([r.amplitude for r in result], [0., .25, .5, 1., 2.])
        self.assertEqual([r.repeats for r in result], [1, 3, 3, 3, 3])
        self.assertTrue(all(r.eligible_cells == 148 for r in result))
