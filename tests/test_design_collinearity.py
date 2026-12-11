import importlib.util
import unittest


@unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
class CollinearityTests(unittest.TestCase):
    def assess(self, x):
        from src.design_collinearity import assess_collinearity
        return assess_collinearity(x)

    def test_orthogonal_predictors(self):
        r = self.assess([[1, a, b] for a in (-1, 1) for b in (-1, 1)] * 2)
        self.assertEqual(r.numerical_rank, 2)
        self.assertAlmostEqual(r.standardized_condition_number, 1)
        for v in r.variance_inflation_factors:
            self.assertAlmostEqual(v, 1)

    def test_near_collinearity_matches_correlation_reference(self):
        import numpy as np
        a = np.arange(10.)
        b = a + .01 * (a % 2)
        x = np.column_stack((np.ones(10), a, b))
        r = self.assess(x)
        expected = 1 / (1 - np.corrcoef(a, b)[0, 1] ** 2)
        self.assertGreater(r.standardized_condition_number, 100)
        for v in r.variance_inflation_factors:
            self.assertAlmostEqual(v / expected, 1, places=7)

    def test_constant_and_duplicate_predictors(self):
        for x in ([[1, 2, i] for i in range(6)],
                  [[1, i, i] for i in range(6)]):
            r = self.assess(x)
            self.assertEqual(r.numerical_rank, 1)
            self.assertIsNone(r.variance_inflation_factors)
            self.assertIsNone(r.standardized_condition_number)

    def test_scale_and_translation_invariance(self):
        a = [[1, i, i % 2] for i in range(8)]
        b = [[1, 100 * i + 30, -3 * (i % 2) + 2] for i in range(8)]
        x, y = self.assess(a), self.assess(b)
        self.assertAlmostEqual(x.standardized_condition_number, y.standardized_condition_number)
        for u, v in zip(x.variance_inflation_factors, y.variance_inflation_factors):
            self.assertAlmostEqual(u, v)

    def test_invalid_inputs(self):
        for x in ([[1, 0], [1, 1]], [[0, 1], [1, 2], [1, 3]],
                  [[1, 0], [1, float("nan")], [1, 2]], [[1], [1], [1]]):
            with self.assertRaises(ValueError):
                self.assess(x)
