import unittest
from src.dashboard_ml_uncertainty import intervals

class TestUncertainty(unittest.TestCase):
    def test_perfect(self):
        r=intervals([0,0,1,1],[0,0,1,1])
        self.assertEqual(r["auc"]["interval"],[1,1])
        self.assertEqual(r["brier"]["interval"],[0,0])
    def test_invalid(self):
        for y,p in [([0,1],[0,1]),([0,0,1,1],[0,0,1,2]),([0,0],[0,0])]:
            with self.assertRaises(ValueError): intervals(y,p)
    def test_repeat(self):
        y=[0,0,1,1]; p=[.1,.7,.4,.9]
        self.assertEqual(intervals(y,p),intervals(y,p))
