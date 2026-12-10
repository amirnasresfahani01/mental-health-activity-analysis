import unittest

from src.contrast_sensitivity import leave_one_participant_out


def sample(a, b):
    return leave_one_participant_out(
        ((f"synthetic-a-{i}", v) for i, v in enumerate(a)),
        ((f"synthetic-b-{i}", v) for i, v in enumerate(b)),
    )


class ContrastSensitivityTests(unittest.TestCase):
    def test_influential_observation(self):
        r = sample([0, 0, 9], [2, 2, 2])
        self.assertEqual((r.mean_difference, r.deletions), (1, 6))
        self.assertEqual((r.minimum_deleted_difference, r.maximum_deleted_difference),
                         (-2, 2.5))
        self.assertEqual((r.maximum_absolute_change, r.sign_reversals), (3, 1))

    def test_constant_groups(self):
        r = sample([5, 5], [2, 2, 2])
        self.assertEqual((r.minimum_deleted_difference, r.maximum_deleted_difference,
                          r.maximum_absolute_change, r.sign_reversals), (3, 3, 0, 0))

    def test_zero_full_contrast(self):
        r = sample([0, 4], [2, 2])
        self.assertEqual((r.mean_difference, r.minimum_deleted_difference,
                          r.maximum_deleted_difference), (0, -2, 2))
        self.assertEqual((r.sign_reversals, r.zero_deleted_differences), (0, 2))

    def test_deleted_zero_is_not_reversal(self):
        r = sample([2, 4], [2, 2])
        self.assertEqual((r.sign_reversals, r.zero_deleted_differences), (0, 1))

    def test_order_and_direction(self):
        a, b = [0.1, 1, 4], [2, 3]
        r, s = sample(a, b), sample(b[::-1], a[::-1])
        self.assertEqual(r.mean_difference, -s.mean_difference)
        self.assertEqual(r.minimum_deleted_difference, -s.maximum_deleted_difference)
        self.assertEqual(r.maximum_absolute_change, s.maximum_absolute_change)
        self.assertEqual(r.sign_reversals, s.sign_reversals)

    def test_agrees_with_direct_refit(self):
        a, b = [1, 8, 4, 3], [2, 7, 9]
        r = sample(a, b)
        direct = [sum(a[:i]+a[i+1:])/(len(a)-1)-sum(b)/len(b)
                  for i in range(len(a))]
        direct += [sum(a)/len(a)-sum(b[:i]+b[i+1:])/(len(b)-1)
                   for i in range(len(b))]
        self.assertAlmostEqual(r.minimum_deleted_difference, min(direct))
        self.assertAlmostEqual(r.maximum_deleted_difference, max(direct))

    def test_small_groups(self):
        for a in ([], [1]):
            with self.assertRaises(ValueError):
                sample(a, [2, 3])

    def test_duplicates(self):
        with self.assertRaisesRegex(ValueError, "Repeated"):
            leave_one_participant_out([("x", 1), ("y", 2)], [("x", 2), ("z", 3)])

    def test_bad_values_and_ids(self):
        for v in (None, True, -1, "1", float("nan"), float("inf"), 10**400):
            with self.subTest(v=type(v).__name__), self.assertRaises(ValueError):
                sample([1, v], [2, 3])
        for key in ("", " padded ", None):
            with self.assertRaises(ValueError):
                leave_one_participant_out([(key, 1), ("y", 2)], [("z", 2), ("w", 3)])

    def test_no_identifiers_or_per_deletion_vector(self):
        r = sample([1, 2], [3, 4])
        self.assertNotIn("synthetic-", repr(r))
        self.assertFalse(hasattr(r, "deleted_values"))
