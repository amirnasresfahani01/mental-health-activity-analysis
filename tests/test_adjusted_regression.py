import importlib.util
import unittest


@unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
class HC3Tests(unittest.TestCase):
    def fit(self, x, y):
        from src.adjusted_regression import fit_hc3
        return fit_hc3(x, y)

    def test_group_mean_and_manual_hc3(self):
        # Each group has three values; group leverage is 1/3.
        r = self.fit([[1, 0]] * 3 + [[1, 1]] * 3, [1, 2, 3, 3, 5, 7])
        self.assertAlmostEqual(r.coefficients[0], 2)
        self.assertAlmostEqual(r.coefficients[1], 3)
        self.assertAlmostEqual(r.hc3_standard_errors[0], (2 / 4) ** .5)
        self.assertAlmostEqual(r.hc3_standard_errors[1], (10 / 4) ** .5)
        self.assertAlmostEqual(r.max_leverage, 1 / 3)
        self.assertEqual(r.residual_df, 4)

    def test_agrees_with_direct_sandwich(self):
        import numpy as np
        x = np.array([[1, i, i % 2] for i in range(8)], dtype=float)
        y = np.array([3, 8, 2, 7, 9, 3, 8, 12], dtype=float)
        gram = np.linalg.inv(x.T @ x)
        beta = gram @ x.T @ y
        h = np.diag(x @ gram @ x.T)
        e = (y - x @ beta) / (1 - h)
        cov = gram @ x.T @ np.diag(e ** 2) @ x @ gram
        r = self.fit(x, y)
        np.testing.assert_allclose(r.coefficients, beta, atol=1e-10)
        np.testing.assert_allclose(r.hc3_standard_errors, np.sqrt(np.diag(cov)), atol=1e-10)

    def test_rank_deficiency(self):
        with self.assertRaisesRegex(ValueError, "Rank-deficient"):
            self.fit([[1, 1]] * 4, [1, 2, 3, 4])

    def test_unit_leverage(self):
        with self.assertRaisesRegex(ValueError, "leverage"):
            self.fit([[1, 0], [1, 0], [1, 1]], [1, 2, 3])

    def test_nonfinite_inputs(self):
        with self.assertRaisesRegex(ValueError, "finite"):
            self.fit([[1], [1]], [1, float("nan")])

    def test_shape_and_residual_df(self):
        for x, y in [([[1], [1]], [1]), ([[1, 0], [1, 1]], [1, 2])]:
            with self.subTest(x=x, y=y), self.assertRaises(ValueError):
                self.fit(x, y)
