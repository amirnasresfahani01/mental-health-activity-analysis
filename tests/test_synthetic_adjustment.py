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

    def test_prefit_and_blocked_screen(self):
        from src.synthetic_adjustment import run_demo
        r = run_demo()
        self.assertEqual(r["collinearity"]["numerical_rank"], 3)
        self.assertEqual(r["collinearity"]["observations"], 36)
        self.assertFalse(r["blocked_screen"]["passes_screening"])
        self.assertEqual(r["blocked_screen"]["reasons"], ["sparse_shared_strata"])
        self.assertFalse(r["publication_authorized_for_human_data"])

    def test_numerical_screen_precedes_fit(self):
        from unittest.mock import patch
        from src.design_collinearity import CollinearitySummary
        from src.synthetic_adjustment import run_demo
        with patch("src.design_collinearity.assess_collinearity",
                   return_value=CollinearitySummary(36, 3, 2, None, None)), \
             patch("src.adjusted_regression.fit_hc3") as fit:
            with self.assertRaisesRegex(ValueError, "numerical design"):
                run_demo()
            fit.assert_not_called()

    def test_full_covariance_and_vif(self):
        import numpy as np
        from src.synthetic_adjustment import run_demo
        r = run_demo()
        np.testing.assert_allclose(r["collinearity"]["variance_inflation_factors"],
                                   [1.125, 1.125, 1.], atol=1e-12)
        cov = np.asarray(r["adjusted"]["hc3_covariance"])
        np.testing.assert_allclose(cov, cov.T, atol=1e-12)
        np.testing.assert_allclose(np.diag(cov),
                                   np.square(r["adjusted"]["hc3_standard_errors"]),
                                   atol=1e-12)
