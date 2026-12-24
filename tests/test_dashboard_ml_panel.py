import importlib.util
import unittest

HAS_DASHBOARD = importlib.util.find_spec("sklearn") is not None
if HAS_DASHBOARD:
    import numpy as np
    from src.dashboard_ml_panel import uncertainty_rows


@unittest.skipUnless(HAS_DASHBOARD, "requires the locked dashboard dependency group")
class TestPanel(unittest.TestCase):
    def test_rows(self):
        y = np.repeat([0,1],12)
        rows = uncertainty_rows(y, {'Perfect': {'probabilities': y}}, 100)
        self.assertEqual(len(rows),3)
        self.assertEqual({r['Metric'] for r in rows},{'auc','ap','brier'})
        for r in rows:
            self.assertEqual(r['Lower 95%'],r['Estimate'])
            self.assertEqual(r['Upper 95%'],r['Estimate'])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            uncertainty_rows([0,1],{'Small':{'probabilities':[0,1]}},100)
