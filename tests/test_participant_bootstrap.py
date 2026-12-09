import importlib.util
import unittest
from unittest.mock import patch

from examples.synthetic_probability_evaluation import overlapping_rows
from src.participant_bootstrap import _percentile, evaluate_participant_bootstrap
from src.synthetic_cross_validation import evaluate_cross_validation
from src.synthetic_logistic import fit_logistic


class ParticipantBootstrapTests(unittest.TestCase):
    def test_percentile_interpolation(self):
        self.assertAlmostEqual(_percentile([3, 1, 2, 4], .25), 1.75)
        self.assertEqual(_percentile([2, 2], .975), 2)

    def test_invalid_settings(self):
        for repeats in (0, 1, True, 2.5, 10001):
            with self.assertRaises(ValueError):
                evaluate_participant_bootstrap([], repeats=repeats)
        with self.assertRaises(ValueError):
            evaluate_participant_bootstrap([], bootstrap_seed=True)
        rows = overlapping_rows()
        with self.assertRaises(ValueError):
            evaluate_participant_bootstrap(rows + rows[:1], repeats=2)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
    def test_oof_parity_and_reproducibility(self):
        rows = overlapping_rows()
        with patch("src.participant_bootstrap.fit_logistic", wraps=fit_logistic) as fit:
            result = evaluate_participant_bootstrap(rows, repeats=30)
        self.assertEqual(fit.call_count, 5)
        self.assertEqual(result.participant_count, 80)
        expected = evaluate_cross_validation(rows).logistic_probability
        for interval in result.intervals:
            self.assertAlmostEqual(interval.estimate, getattr(expected, interval.metric))
            self.assertTrue(0 <= interval.lower <= interval.upper <= 1)
        self.assertEqual(result, evaluate_participant_bootstrap(reversed(rows), repeats=30))

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
    def test_stratified_resamples(self):
        from src.participant_bootstrap import _metrics
        def checked(pairs):
            self.assertEqual(len(pairs), 80)
            self.assertEqual(sum(y for y, _ in pairs), 40)
            return _metrics(pairs)
        with patch("src.participant_bootstrap._metrics", side_effect=checked) as metric:
            evaluate_participant_bootstrap(overlapping_rows(), repeats=12)
        self.assertEqual(metric.call_count, 13)
