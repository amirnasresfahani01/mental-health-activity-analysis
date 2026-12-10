import importlib.util
import unittest
from unittest.mock import patch
from examples.synthetic_probability_evaluation import overlapping_rows
from src.missingness_stress import _mask, evaluate_missingness
from src.synthetic_cross_validation import evaluate_cross_validation
from src.synthetic_logistic import fit_logistic


class MissingnessStressTests(unittest.TestCase):
    def test_mask_endpoints_and_nesting(self):
        features = overlapping_rows()[1][2]
        names = ("mean_activity", "zero_fraction")
        for repeat in range(20):
            a, n = _mask(features, names, "x", 0., repeat, 2029)
            self.assertEqual((a, n), (features, 0))
            b, n = _mask(features, names, "x", 1., repeat, 2029)
            self.assertEqual(n, 2)
            self.assertTrue(all(getattr(b, k) is None for k in names))
            low, _ = _mask(features, names, "x", .1, repeat, 2029)
            high, _ = _mask(features, names, "x", .5, repeat, 2029)
            for k in names:
                if getattr(low, k) is None:
                    self.assertIsNone(getattr(high, k))
            self.assertEqual(b.included_minutes, features.included_minutes)

    def test_invalid_inputs(self):
        for repeats in (0, True, 101, 2.5):
            with self.assertRaises(ValueError):
                evaluate_missingness([], repeats=repeats)
        with self.assertRaises(ValueError):
            evaluate_missingness([], mask_seed=True)
        rows = overlapping_rows()
        with self.assertRaises(ValueError):
            evaluate_missingness(rows + rows[:1])

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
    def test_baseline_and_fixed_fits(self):
        rows = overlapping_rows()
        with patch("src.missingness_stress.fit_logistic", wraps=fit_logistic) as fit:
            result = evaluate_missingness(rows, repeats=3)
        self.assertEqual(fit.call_count, 5)
        baseline = evaluate_cross_validation(rows).logistic_probability
        for key in ("roc_auc", "average_precision", "brier_score"):
            self.assertAlmostEqual(getattr(result[0], key), getattr(baseline, key))
        self.assertEqual(result[0].mean_masked_cells, 0)
        self.assertEqual(result[-1].mean_masked_cells, result[-1].eligible_cells)
        self.assertEqual(result, evaluate_missingness(reversed(rows), repeats=3))
        self.assertEqual([r.fraction for r in result], [0., .1, .25, .5, 1.])
        self.assertEqual([r.repeats for r in result], [1, 3, 3, 3, 3])
        self.assertEqual(sorted(r.mean_masked_cells for r in result),
                         [r.mean_masked_cells for r in result])
