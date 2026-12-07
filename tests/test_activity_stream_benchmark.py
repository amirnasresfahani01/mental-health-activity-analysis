"""Check independent analytic expectations for synthetic data."""
import unittest
from benchmarks.activity_stream import expected_summary
from src.activity_summary import summarize_activity

class BenchmarkExpectationTests(unittest.TestCase):
    def test_partial_and_complete_cycles(self):
        for n in (1, 2, 255, 256, 257, 512, 1000):
            with self.subTest(rows=n):
                self.assertEqual(expected_summary(n), summarize_activity(i % 256 for i in range(n)))

    def test_nonpositive_rows(self):
        for n in (0, -1):
            with self.subTest(rows=n), self.assertRaises(ValueError):
                expected_summary(n)
