import unittest
from src.participant_split import split_participants


class ParticipantSplitTests(unittest.TestCase):
    def setUp(self):
        self.rows = [(f"synthetic-{label}-{i}", label) for label in (0, 1) for i in range(12)]

    def test_stratified_disjoint_complete(self):
        split = split_participants(self.rows)
        self.assertEqual(len(split.train), 18)
        self.assertEqual(len(split.test), 6)
        self.assertFalse(set(split.train) & set(split.test))
        self.assertEqual(set(split.train) | set(split.test), dict(self.rows).keys())
        self.assertEqual(sum(dict(self.rows)[i] for i in split.test), 3)

    def test_repeated_windows_and_order(self):
        self.assertEqual(split_participants(self.rows), split_participants(reversed(self.rows * 4)))

    def test_seed(self):
        self.assertEqual(split_participants(self.rows, seed=7), split_participants(self.rows, seed=7))
        self.assertNotEqual(split_participants(self.rows, seed=7), split_participants(self.rows, seed=8))

    def test_small_classes_and_extreme_fractions(self):
        rows = [("a", 0), ("b", 0), ("c", 1), ("d", 1)]
        for fraction in (.001, .999):
            split = split_participants(rows, test_fraction=fraction)
            self.assertEqual(len(split.train), 2)
            self.assertEqual(len(split.test), 2)

    def test_conflicting_and_invalid_labels(self):
        for row in ((self.rows[0][0], 1), ("", 0), ("x", True), ("x", 2)):
            with self.assertRaises(ValueError):
                split_participants(self.rows + [row])

    def test_insufficient_unique_participants(self):
        with self.assertRaises(ValueError):
            split_participants([("a", 0), ("b", 1)] * 10)

    def test_invalid_parameters(self):
        for fraction in (0, 1, True, float("nan"), float("inf"), "0.5"):
            with self.assertRaises(ValueError):
                split_participants(self.rows, test_fraction=fraction)
        with self.assertRaises(ValueError):
            split_participants(self.rows, seed=True)
