import unittest
from src.dashboard_robustness import coverage_sweep, leave_one_out, outlier_stress

class RobustnessTests(unittest.TestCase):
    def setUp(self):
        self.rows=[('SYN-1','Pattern A',1,.8),('SYN-2','Pattern A',3,1),('SYN-3','Pattern B',5,1),('SYN-4','Pattern B',7,.9)]
    def test_baseline(self):
        self.assertEqual(coverage_sweep(self.rows)[0].difference,4)
    def test_denominator(self):
        self.assertEqual(coverage_sweep(self.rows,[1])[0].counts,((2,1,1),(2,1,1)))
    def test_threshold(self):
        self.assertEqual(coverage_sweep(self.rows,[1])[0].difference,2)
    def test_empty(self):
        self.assertIsNone(coverage_sweep([], [1])[0].difference)
    def test_missing(self):
        self.assertEqual(coverage_sweep([('SYN-1','Pattern A',None,1)])[0].counts[0],(1,0,1))
    def test_invalid_coverage(self):
        with self.assertRaises(ValueError): coverage_sweep([('SYN-1','Pattern A',1,float('nan'))])
    def test_invalid_threshold(self):
        with self.assertRaises(ValueError): coverage_sweep(self.rows,[2])
    def test_duplicate(self):
        with self.assertRaises(ValueError): coverage_sweep(self.rows+self.rows)
    def test_influence(self):
        self.assertEqual(leave_one_out([r[:3] for r in self.rows])[0],('SYN-1',3,-1))
    def test_outlier(self):
        results, base=outlier_stress([r[:3] for r in self.rows]); self.assertEqual(base,4); self.assertEqual(results[0],('SYN-1',2))
    def test_invalid_multiplier(self):
        with self.assertRaises(ValueError): outlier_stress([],0)
