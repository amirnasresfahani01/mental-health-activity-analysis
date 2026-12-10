import unittest

from src.multiplicity import holm_adjust


class HolmTests(unittest.TestCase):
    def test_reference_example(self):
        for actual, expected in zip(holm_adjust([.04, .01, .03]), [.06, .03, .06]):
            self.assertAlmostEqual(actual, expected)

    def test_ties(self):
        self.assertEqual(holm_adjust([.1, .1, .1]), (0.30000000000000004,) * 3)

    def test_cap_and_zero(self):
        self.assertEqual(holm_adjust([0, .8, .9, 1]), (0, 1, 1, 1))

    def test_singleton(self):
        self.assertEqual(holm_adjust([.25]), (.25,))

    def test_order_invariance(self):
        a = [.01, .8, .05, .02]
        self.assertEqual(holm_adjust(a)[::-1], holm_adjust(reversed(a)))

    def test_monotonic_and_not_smaller(self):
        raw = [.001, .01, .012, .04, .8]
        result = holm_adjust(raw)
        self.assertEqual(tuple(sorted(result)), result)
        self.assertTrue(all(a <= b <= 1 for a, b in zip(raw, result)))

    def test_missing_and_invalid_are_not_dropped(self):
        for value in (None, True, "0.1", -0.1, 1.1, float("nan"), float("inf"), 10**400):
            with self.subTest(kind=type(value).__name__), self.assertRaises(ValueError):
                holm_adjust([.01, value])

    def test_empty(self):
        with self.assertRaises(ValueError):
            holm_adjust([])
