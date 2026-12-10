import unittest

from src.exact_contrast import exact_mean_contrast


def sample(a, b, **kwargs):
    return exact_mean_contrast(
        [(f"synthetic-a-{i}", v) for i, v in enumerate(a)],
        [(f"synthetic-b-{i}", v) for i, v in enumerate(b)], **kwargs
    )


class ExactContrastTests(unittest.TestCase):
    def test_hand_enumerated_six_partitions(self):
        r = sample([0, 1], [2, 3])
        self.assertEqual((r.partitions, r.exceedances), (6, 2))
        self.assertEqual(r.mean_difference, -2)
        self.assertEqual(r.p_value, 1 / 3)

    def test_tied_values_are_distinct_participants(self):
        r = sample([1, 1], [2, 2])
        self.assertEqual((r.partitions, r.exceedances), (6, 2))

    def test_constant_groups(self):
        r = sample([3, 3], [3, 3, 3])
        self.assertEqual((r.mean_difference, r.partitions, r.exceedances, r.p_value),
                         (0, 10, 10, 1))

    def test_unequal_sizes(self):
        r = sample([0, 1], [2, 3, 4])
        self.assertEqual((r.partitions, r.exceedances, r.mean_difference), (10, 2, -2.5))

    def test_direction_and_order(self):
        a, b = [0.1, 0.3, 0.5], [0.2, 0.4]
        r, s = sample(a, b), sample(b[::-1], a[::-1])
        self.assertEqual(r.mean_difference, -s.mean_difference)
        self.assertEqual((r.partitions, r.exceedances, r.p_value),
                         (s.partitions, s.exceedances, s.p_value))

    def test_exact_floating_ties(self):
        r = sample([0.1, 0.1], [0.2, 0.2])
        self.assertEqual(r.exceedances, 2)

    def test_cap_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "budget"):
            sample([1, 2], [3, 4], max_partitions=5)
        self.assertEqual(sample([1, 2], [3, 4], max_partitions=6).partitions, 6)

    def test_duplicate_identifiers(self):
        for a, b in (([("x", 1), ("x", 2)], [("y", 3), ("z", 4)]),
                     ([("x", 1), ("y", 2)], [("x", 3), ("z", 4)])):
            with self.assertRaisesRegex(ValueError, "Repeated"):
                exact_mean_contrast(a, b)

    def test_invalid_identifiers(self):
        for key in ("", " padded ", None):
            with self.assertRaises(ValueError):
                exact_mean_contrast([(key, 1), ("y", 2)], [("z", 3), ("w", 4)])

    def test_invalid_values(self):
        for value in (True, None, "1", -1, float("nan"), float("inf"), 10**400):
            with self.subTest(value=type(value).__name__), self.assertRaises(ValueError):
                sample([1, value], [2, 3])

    def test_invalid_group_sizes_and_cap(self):
        for a, b in (([], [1, 2]), ([1], [2, 3]), ([1]*13, [2]*12)):
            with self.assertRaises(ValueError):
                sample(a, b)
        for cap in (0, True, 1.5, 100001):
            with self.assertRaises(ValueError):
                sample([1, 2], [3, 4], max_partitions=cap)

    def test_generators(self):
        self.assertEqual(sample(iter([0, 1]), iter([2, 3])), sample([0, 1], [2, 3]))
