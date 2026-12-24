import importlib.util
import unittest

HAS_DASHBOARD = importlib.util.find_spec("sklearn") is not None
if HAS_DASHBOARD:
    import numpy as np
    from src.dashboard_ml import fixture,evaluate


@unittest.skipUnless(HAS_DASHBOARD, "requires the locked dashboard dependency group")
class TestML(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.y,cls.results=evaluate()
    def test_unique(self): self.assertEqual(len(set(fixture()[0])),120)
    def test_balanced(self): self.assertEqual(sum(self.y),60)
    def test_predictions(self):
        for r in self.results.values(): self.assertTrue(np.all((r['probabilities']>=0)&(r['probabilities']<=1)))
    def test_metrics(self):
        for r in self.results.values():
            for k in ('auc','ap','brier'): self.assertTrue(0<=r[k]<=1)
    def test_importance(self):
        for r in self.results.values(): self.assertEqual(len(r['importance']),4)
    def test_repeat(self):
        _,other=evaluate()
        for n,r in self.results.items(): np.testing.assert_array_equal(r['probabilities'],other[n]['probabilities'])
