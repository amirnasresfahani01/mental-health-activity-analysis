"""Tests using synthetic values only; no human activity data."""

import unittest
from src.activity_summary import ActivitySummary, summarize_activity


class ActivitySummaryTests(unittest.TestCase):
    def test_reference_example(self):
        self.assertEqual(summarize_activity([120, 85, 0, 145, 150]),
                         ActivitySummary(5, 500, 0, 150, 100.0, 1))

    def test_independent_example(self):
        self.assertEqual(summarize_activity([80, 120, 40, 160, 200]),
                         ActivitySummary(5, 600, 40, 200, 120.0, 0))

    def test_single_zero(self):
        self.assertEqual(summarize_activity([0]), ActivitySummary(1, 0, 0, 0, 0.0, 1))

    def test_generator(self):
        self.assertEqual(summarize_activity(i % 4 for i in range(1000)),
                         ActivitySummary(1000, 1500, 0, 3, 1.5, 250))

    def test_large_integer_total(self):
        value = 2 ** 63
        self.assertEqual(summarize_activity([value, value]).total, 2 ** 64)

    def test_empty_input(self):
        with self.assertRaises(ValueError):
            summarize_activity(iter(()))

    def test_negative_counts(self):
        with self.assertRaises(ValueError):
            summarize_activity([5, -1])

    def test_invalid_types(self):
        for invalid in [True, False, None, '12', 12.0, float('nan'), float('inf')]:
            with self.subTest(invalid=invalid), self.assertRaises(TypeError):
                summarize_activity([1, invalid])

    def test_zero_not_missing(self):
        self.assertEqual(summarize_activity([0, 10]).mean, 5.0)
        with self.assertRaises(TypeError):
            summarize_activity([None, 10])


if __name__ == '__main__':
    unittest.main()
