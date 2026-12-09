import importlib.util
import unittest
from src.ranking_curves import ranking_curves, curve_areas, RankingPoint
from src.probability_metrics import probability_metrics
from src.synthetic_cross_validation import evaluate_cross_validation
from examples.synthetic_probability_evaluation import overlapping_rows


class RankingCurveTests(unittest.TestCase):
    def test_endpoints_and_ties(self):
        c = ranking_curves([0, 1, 0, 1], [.5]*4)
        self.assertEqual(c.points, (RankingPoint(0, 0), RankingPoint(2, 2)))
        self.assertEqual(curve_areas(c), (.5, .5))

    def test_known_ranking(self):
        c = ranking_curves([0, 0, 1, 1], [.1, .4, .35, .8])
        self.assertEqual(c.points, tuple(RankingPoint(*p) for p in
                                        [(0, 0), (0, 1), (1, 1), (1, 2), (2, 2)]))
        auc, ap = curve_areas(c)
        self.assertEqual(auc, .75)
        self.assertAlmostEqual(ap, 5/6)

    def test_area_parity(self):
        y = [0, 1, 1, 0, 0, 1, 0]
        p = [.5, .5, .8, .2, .8, .1, .5]
        m = probability_metrics(y, p)
        auc, ap = curve_areas(ranking_curves(y, p))
        self.assertAlmostEqual(auc, m.roc_auc)
        self.assertAlmostEqual(ap, m.average_precision)
        self.assertEqual(ranking_curves(y, p), ranking_curves(y[::-1], p[::-1]))

    def test_invalid(self):
        for y, p in (([0], [.2]), ([0, 1], [.2]), ([0, 1], [.2, float("nan")])):
            with self.assertRaises(ValueError):
                ranking_curves(y, p)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
    def test_synthetic_opt_in(self):
        rows = overlapping_rows()
        self.assertIsNone(evaluate_cross_validation(rows).logistic_curves)
        r = evaluate_cross_validation(rows, include_synthetic_curves=True)
        self.assertEqual(r.logistic_curves.points[-1], RankingPoint(40, 40))
        auc, ap = curve_areas(r.logistic_curves)
        self.assertAlmostEqual(auc, r.logistic_probability.roc_auc)
        self.assertAlmostEqual(ap, r.logistic_probability.average_precision)
