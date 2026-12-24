import importlib.util
import unittest

HAS_DASHBOARD = importlib.util.find_spec("sklearn") is not None
if HAS_DASHBOARD:
    import numpy as np
    from src.dashboard_ml_uncertainty import intervals


@unittest.skipUnless(HAS_DASHBOARD, "requires the locked dashboard dependency group")
class TestIntervals(unittest.TestCase):
    def setUp(self):
        self.y = np.repeat([0,1], 12)
    def test_perfect(self):
        r = intervals(self.y,self.y,100)
        self.assertEqual(r['auc']['interval'],[1,1])
        self.assertEqual(r['brier']['interval'],[0,0])
    def test_repeat(self):
        p = np.linspace(.1,.9,24)
        self.assertEqual(intervals(self.y,p,100),intervals(self.y,p,100))
    def test_invalid(self):
        for p in (np.full(24,np.nan),np.full(24,2),np.ones(23)):
            with self.assertRaises(ValueError): intervals(self.y,p,100)
    def test_small(self):
        with self.assertRaises(ValueError): intervals([0,1],[0,1],100)
    def test_replicates(self):
        with self.assertRaises(ValueError): intervals(self.y,self.y,99)
