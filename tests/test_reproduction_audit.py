import unittest
from examples.audit_synthetic_reproduction import compare


class ReproductionAuditTests(unittest.TestCase):
    def test_numeric_tolerance(self):
        self.assertAlmostEqual(compare({"a": [0.2 + 1e-14, 2]},
                                       {"a": [0.2, 2]}), 1e-14)
        with self.assertRaises(ValueError):
            compare(0.2 + 1e-8, 0.2)
        with self.assertRaises(ValueError):
            compare(2 + 1e-14, 2)

    def test_structural_and_nonfinite_failures(self):
        for actual, expected in (({"a": 1}, {"b": 1}), ([1], [1, 2]),
                                 (True, 1), (float("nan"), .2),
                                 ("a", "b"), (None, False)):
            with self.assertRaises(ValueError):
                compare(actual, expected)
