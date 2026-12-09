import unittest
from src.integrated_features import SyntheticFeatures
from src.participant_split import ParticipantSplit
from src.training_preprocessing import fit_preprocessor


def fixture(mean=None, zero=None, m10=None):
    return SyntheticFeatures(3, 3, 3, 4320, mean, zero, m10,
                             None, None, None, None, None, None, None, None)


class TrainingPreprocessingTests(unittest.TestCase):
    def setUp(self):
        self.split = ParticipantSplit(("a", "b", "c"), ("d",))
        self.rows = [("a", fixture(10, .2)), ("b", fixture(30, .2)),
                     ("c", fixture(None, .2))]

    def test_training_statistics(self):
        p = fit_preprocessor(self.rows, self.split)
        self.assertEqual(p.names, ("mean_activity", "zero_fraction"))
        self.assertEqual(p.medians, (20, .2))
        self.assertAlmostEqual(p.centers[0], 20)
        self.assertAlmostEqual(p.scales[0], (200/3)**.5)
        self.assertEqual(p.scales[1], 1)
        self.assertEqual(p.transform(fixture()), (0, 0))

    def test_holdout_extreme_does_not_change_fit(self):
        p = fit_preprocessor(self.rows, self.split)
        before = (p.medians, p.centers, p.scales)
        self.assertGreater(p.transform(fixture(100000, .2, 999))[0], 1000)
        self.assertEqual((p.medians, p.centers, p.scales), before)
        self.assertEqual(len(p.transform(fixture(20, .2, 999))), 2)

    def test_reject_test_and_unknown_ids(self):
        for identifier in ("d", "unknown", "a"):
            with self.assertRaises(ValueError):
                fit_preprocessor(self.rows + [(identifier, fixture(50))], self.split)

    def test_missing_training_id(self):
        with self.assertRaises(ValueError):
            fit_preprocessor(self.rows[:2], self.split)

    def test_overlap(self):
        with self.assertRaises(ValueError):
            fit_preprocessor(self.rows, ParticipantSplit(("a", "b", "c"), ("a",)))

    def test_invalid_values(self):
        p = fit_preprocessor(self.rows, self.split)
        for v in (float("nan"), float("inf"), True, "bad"):
            with self.assertRaises(ValueError):
                p.transform(fixture(v))
            with self.assertRaises(ValueError):
                fit_preprocessor([("a", fixture(v)), *self.rows[1:]], self.split)

    def test_all_missing(self):
        with self.assertRaises(ValueError):
            fit_preprocessor([(i, fixture()) for i in self.split.train], self.split)
