import importlib.util
import unittest
from collections import Counter
from unittest.mock import patch

from examples.synthetic_probability_evaluation import overlapping_rows
from src.participant_split import ParticipantSplit
from src.refit_bootstrap import _expand_split, evaluate_refit_bootstrap
from src.synthetic_logistic import fit_logistic


class RefitBootstrapTests(unittest.TestCase):
    def test_grouped_copy_expansion(self):
        counts = Counter({"a": 3, "b": 2, "c": 1})
        train, test = _expand_split(ParticipantSplit(("a", "c"), ("b",)), counts)
        self.assertEqual(len(train), 4)
        self.assertEqual(len(test), 2)
        self.assertFalse({i for i, _ in train} & {i for i, _ in test})
        with self.assertRaises(ValueError):
            _expand_split(ParticipantSplit(("a",), ("a",)), counts)

    def test_invalid_inputs(self):
        for repeats in (0, 1, True, 1001, 2.5):
            with self.assertRaises(ValueError):
                evaluate_refit_bootstrap([], repeats=repeats)
        with self.assertRaises(ValueError):
            evaluate_refit_bootstrap([], bootstrap_seed=True)
        rows = overlapping_rows()
        with self.assertRaises(ValueError):
            evaluate_refit_bootstrap(rows + rows[:1])

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
    def test_refits_and_reproducibility(self):
        rows = overlapping_rows()
        with patch("src.refit_bootstrap.fit_logistic", wraps=fit_logistic) as fit:
            result = evaluate_refit_bootstrap(rows, repeats=5)
        self.assertEqual(fit.call_count, 5 * result.completed)
        self.assertEqual(result.completed + result.insufficient_unique, 5)
        self.assertEqual(result.participant_count, 80)
        self.assertAlmostEqual(result.intervals[0].estimate, .613125)
        self.assertEqual(result, evaluate_refit_bootstrap(reversed(rows), repeats=5))
        for interval in result.intervals:
            self.assertTrue(0 <= interval.lower <= interval.upper <= 1)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
    def test_draws_with_insufficient_groups_fail(self):
        rows = [r for r in overlapping_rows() if int(r[0].split("-")[-1]) < 5]
        with patch("src.refit_bootstrap.Random") as rng:
            rng.return_value.choice.side_effect = lambda group: group[0]
            with self.assertRaisesRegex(ValueError, "Fewer than two"):
                evaluate_refit_bootstrap(rows, repeats=2)
