import importlib.util
import unittest
from src.synthetic_logistic import binary_metrics, fit_logistic, evaluate_baseline
from src.integrated_features import SyntheticFeatures


def invented_rows():
    return [(f"fixture-{label}-{i}", label,
             SyntheticFeatures(3, 3, 3, 4320, 20+80*label+i, .2,
                               None, None, None, None, None, None, None, None, None))
            for label in (0, 1) for i in range(20)]


class BinaryMetricTests(unittest.TestCase):
    def test_known_confusion(self):
        r = binary_metrics([0, 0, 1, 1, 1], [0, 1, 1, 0, 1])
        self.assertEqual((r.tn, r.fp, r.fn, r.tp), (1, 1, 1, 2))
        self.assertAlmostEqual(r.accuracy, .6)
        self.assertAlmostEqual(r.f1, 2/3)

    def test_undefined_precision(self):
        r = binary_metrics([0, 1], [0, 0])
        self.assertIsNone(r.precision)
        self.assertEqual(r.f1, 0)

    def test_invalid_metrics(self):
        for labels, predictions in (([], []), ([0], [0, 1]), ([True], [1])):
            with self.assertRaises(ValueError):
                binary_metrics(labels, predictions)


@unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
class LogisticTests(unittest.TestCase):
    def test_symmetric_training(self):
        intercept, slope = fit_logistic([[-1], [-1], [1], [1]], [0, 0, 1, 1])
        self.assertAlmostEqual(intercept, 0)
        self.assertGreater(slope, 0)

    def test_holdout_comparison(self):
        rows = invented_rows()
        r = evaluate_baseline(rows)
        self.assertEqual((r.train_count, r.test_count), (30, 10))
        self.assertEqual(r.majority.accuracy, .5)
        self.assertEqual(r.logistic.accuracy, 1)
        self.assertEqual(r, evaluate_baseline(reversed(rows)))

    def test_duplicate_rejected(self):
        rows = invented_rows()
        with self.assertRaises(ValueError):
            evaluate_baseline(rows + rows[:1])

    def test_invalid_optimizer(self):
        with self.assertRaises(ValueError):
            fit_logistic([[0], [1]], [0, 0])
        with self.assertRaises(ValueError):
            fit_logistic([[0], [1]], [0, 1], penalty=0)
        with self.assertRaises(RuntimeError):
            fit_logistic([[-1], [1]], [0, 1], max_iterations=1)
