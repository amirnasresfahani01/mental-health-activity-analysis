import importlib.util
import unittest


@unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
class InfluenceTests(unittest.TestCase):
    def test_deleted_coefficients_against_refits(self):
        import numpy as np
        from src.adjusted_regression import fit_hc3
        from src.influence_diagnostics import summarize_influence
        x = np.array([[1, i] for i in range(7)], dtype=float)
        y = np.array([1, 3, 2, 5, 6, 8, 20], dtype=float)
        beta = np.array(fit_hc3(x, y).coefficients)
        deleted = [np.abs(beta - np.linalg.lstsq(np.delete(x, i, 0),
                   np.delete(y, i), rcond=None)[0]) for i in range(len(y))]
        report = summarize_influence(x, y)
        np.testing.assert_allclose(report.max_abs_deleted_coefficient_change,
                                   np.max(deleted, axis=0), atol=1e-10)

    def test_cooks_distance_against_direct_formula(self):
        import numpy as np
        from src.influence_diagnostics import summarize_influence
        x = np.array([[1, i] for i in range(6)], dtype=float)
        y = np.array([1, 2, 4, 3, 7, 12], dtype=float)
        beta = np.linalg.lstsq(x, y, rcond=None)[0]
        h = np.diag(x @ np.linalg.inv(x.T @ x) @ x.T)
        e = y - x @ beta
        mse = e @ e / 4
        d = e**2 * h / (2 * mse * (1-h)**2)
        r = summarize_influence(x, y)
        self.assertAlmostEqual(r.max_cooks_distance, max(d))
        self.assertEqual(r.cooks_screen_count, sum(d > 4/6))

    def test_exact_fit_omits_cooks_distance(self):
        from src.influence_diagnostics import summarize_influence
        r = summarize_influence([[1, i] for i in range(5)], [2*i+1 for i in range(5)])
        self.assertIsNone(r.max_cooks_distance)
        self.assertIsNone(r.cooks_screen_count)

    def test_invalid_design_rejected(self):
        from src.influence_diagnostics import summarize_influence
        with self.assertRaises(ValueError):
            summarize_influence([[1, 1]] * 4, [1, 2, 3, 4])

    def test_row_order_invariance(self):
        import numpy as np
        from src.influence_diagnostics import summarize_influence
        x = [[1, i] for i in range(6)]
        y = [2, 4, 3, 7, 5, 12]
        a = summarize_influence(x, y)
        b = summarize_influence(x[::-1], y[::-1])
        np.testing.assert_allclose(a.max_abs_deleted_coefficient_change,
                                   b.max_abs_deleted_coefficient_change, atol=1e-10)
        self.assertAlmostEqual(a.max_cooks_distance, b.max_cooks_distance)
