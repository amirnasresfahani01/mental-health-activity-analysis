import importlib.util
import unittest
from benchmarks.feature_benchmark import benchmark


@unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy environment")
class FeatureBenchmarkTests(unittest.TestCase):
    def test_smoke(self):
        report = benchmark(3, 1)
        self.assertEqual(report["rows"], 4320)
        self.assertTrue(report["exact_feature_parity"])
        for result in report["results"].values():
            self.assertGreater(result["median_seconds"], 0)
            self.assertGreater(result["peak_traced_bytes"], 0)

    def test_invalid_configuration(self):
        for days, repeats in ((2, 1), (366, 1), (3, 0), (3, 11)):
            with self.assertRaises(ValueError):
                benchmark(days, repeats)
