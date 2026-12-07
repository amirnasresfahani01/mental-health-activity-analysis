import importlib.util
import json
import unittest


@unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
class IntegratedAdjustmentTests(unittest.TestCase):
    def test_known_coefficients_and_selection(self):
        from src.synthetic_adjustment import run_demo
        r = run_demo()
        self.assertEqual(r["data_kind"], "synthetic_only")
        self.assertTrue(r["screen"]["passes_screening"])
        self.assertEqual(r["screen"]["complete_cases"], {"condition": 18, "control": 18})
        self.assertEqual(r["screen"]["excluded_cases"], {"condition": 1, "control": 0})
        for actual, expected in zip(r["adjusted"]["coefficients"], [100, -20, 40, 10]):
            self.assertAlmostEqual(actual, expected)
        self.assertAlmostEqual(r["unadjusted_complete_cases"], -20 + 40/3)
        self.assertNotEqual(r["unadjusted_all"], r["unadjusted_complete_cases"])

    def test_diagnostics_and_report_contract(self):
        from src.synthetic_adjustment import run_demo
        r = run_demo()
        self.assertEqual(r["adjusted"]["observations"], 36)
        self.assertEqual(r["adjusted"]["residual_df"], 32)
        self.assertEqual(r["influence"]["observations"], 36)
        self.assertTrue(all(x > 0 for x in r["adjusted"]["hc3_standard_errors"]))
        self.assertNotIn("synthetic-missing", json.dumps(r, allow_nan=False))
        self.assertEqual(r, run_demo())
