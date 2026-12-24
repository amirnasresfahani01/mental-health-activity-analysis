import unittest
from src.dashboard_statistics import compare, bootstrap_fixture

class StatisticsTests(unittest.TestCase):
    def test_fixture(self):
        r=compare(bootstrap_fixture()); self.assertEqual(r.difference,3); self.assertEqual(r.replicates,2000); self.assertLess(r.interval[0],3); self.assertGreater(r.interval[1],3)
    def test_order(self):
        x=bootstrap_fixture(); self.assertEqual(compare(x),compare(reversed(x)))
    def test_small(self):
        r=compare([('SYN-1','Pattern A',0),('SYN-2','Pattern B',2)]); self.assertEqual(r.difference,2); self.assertIsNone(r.interval); self.assertIsNone(r.hedges_g)
    def test_missing(self):
        r=compare([('SYN-1','Pattern A',None)]); self.assertEqual(r.counts[0],(1,0,1)); self.assertIsNone(r.difference)
    def test_duplicate(self):
        with self.assertRaises(ValueError): compare([('SYN-1','Pattern A',0),('SYN-1','Pattern B',1)])
    def test_invalid(self):
        for v in (float('nan'),float('inf'),True):
            with self.assertRaises(ValueError): compare([('SYN-1','Pattern A',v)])
    def test_constant(self):
        r=compare([(f'SYN-{i}', 'Pattern A' if i<10 else 'Pattern B',i//10) for i in range(20)]); self.assertIsNone(r.interval); self.assertIsNone(r.hedges_g)
    def test_signed(self):
        x=bootstrap_fixture(); r=compare([(i,'Pattern B' if c=='Pattern A' else 'Pattern A',v) for i,c,v in x]); self.assertAlmostEqual(r.hedges_g,-compare(x).hedges_g)
    def test_config(self):
        with self.assertRaises(ValueError): compare([],replicates=999)
