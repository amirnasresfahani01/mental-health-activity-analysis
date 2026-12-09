import unittest
from src.probability_metrics import probability_metrics, sigmoid


class ProbabilityTests(unittest.TestCase):
    def test_perfect_and_reverse(self):
        for scores, auc in (([0, 1], 1), ([1, 0], 0)):
            r = probability_metrics([0, 1], scores)
            self.assertEqual(r.roc_auc, auc)
            self.assertEqual(r.brier_score, 1-auc)
        self.assertEqual(probability_metrics([0, 1], [0, 1]).average_precision, 1)

    def test_ties(self):
        r = probability_metrics([0, 1, 0, 1], [.5]*4)
        self.assertEqual((r.roc_auc, r.average_precision, r.brier_score), (.5, .5, .25))

    def test_known_ranking(self):
        r = probability_metrics([0, 0, 1, 1], [.1, .4, .35, .8])
        self.assertEqual(r.roc_auc, .75)
        self.assertAlmostEqual(r.average_precision, 5/6)

    def test_calibration_boundaries(self):
        r = probability_metrics([0, 1, 1], [0, .5, 1], bins=4)
        self.assertEqual(tuple(b.count for b in r.calibration), (1, 0, 1, 1))
        self.assertIsNone(r.calibration[1].mean_probability)
        self.assertEqual(r.calibration[-1].observed_fraction, 1)

    def test_invalid_inputs(self):
        for labels, scores in (([], []), ([0], [.5]), ([0, 1], [.5]),
                               ([0, 1], [0, float("nan")]), ([0, 1], [0, 2]),
                               ([0, True], [0, 1]), ([0, 1], [False, 1])):
            with self.assertRaises(ValueError):
                probability_metrics(labels, scores)

    def test_stable_sigmoid(self):
        self.assertEqual(sigmoid(1000), 1)
        self.assertEqual(sigmoid(-1000), 0)
        self.assertEqual(sigmoid(0), .5)
