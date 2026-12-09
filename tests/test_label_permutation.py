import importlib.util
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from examples.synthetic_probability_evaluation import overlapping_rows
from src.label_permutation import evaluate_label_permutation


class LabelPermutationTests(unittest.TestCase):
    def test_invalid_settings(self):
        for repeats in (0, -1, True, 1.5, 1000):
            with self.assertRaises(ValueError):
                evaluate_label_permutation([], repeats=repeats)
        with self.assertRaises(ValueError):
            evaluate_label_permutation([], permutation_seed=True)

    def test_refits_and_ties(self):
        rows = tuple(overlapping_rows())
        scores = iter((.6, .4, .6, .8))
        def evaluate(sample, **kwargs):
            self.assertEqual(kwargs, {"folds": 5, "seed": 42})
            self.assertEqual(sorted(r[1] for r in sample),
                             sorted(r[1] for r in rows))
            self.assertEqual({r[0]: r[2] for r in sample},
                             {r[0]: r[2] for r in rows})
            return SimpleNamespace(logistic_probability=SimpleNamespace(
                roc_auc=next(scores)))
        with patch("src.label_permutation.evaluate_cross_validation",
                   side_effect=evaluate) as mock:
            result = evaluate_label_permutation(rows, repeats=3)
        self.assertEqual(mock.call_count, 4)
        self.assertEqual(result.null_auc, (.4, .6, .8))
        self.assertEqual(result.exceedances, 2)
        self.assertEqual(result.p_value, .75)
        self.assertTrue(any(
            c.args[0] != mock.call_args_list[0].args[0]
            for c in mock.call_args_list[1:]))

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
    def test_real_pipeline_reproducibility(self):
        rows = tuple(overlapping_rows())
        result = evaluate_label_permutation(rows, repeats=4)
        self.assertAlmostEqual(result.observed_auc, .613125)
        self.assertEqual(result, evaluate_label_permutation(
            reversed(rows), repeats=4))
        self.assertTrue(all(0 <= v <= 1 for v in result.null_auc))
        self.assertGreaterEqual(result.p_value, .2)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
    def test_duplicate_rejected(self):
        rows = tuple(overlapping_rows())
        with self.assertRaises(ValueError):
            evaluate_label_permutation(rows + rows[:1], repeats=1)
