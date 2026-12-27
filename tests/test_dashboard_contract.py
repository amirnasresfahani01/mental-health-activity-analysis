"""Contract tests for the published synthetic dashboard modules."""
import unittest
from src.dashboard_statistics import compare, bootstrap_fixture
from src.dashboard_robustness import coverage_sweep, leave_one_out, outlier_stress


class DashboardContractTests(unittest.TestCase):
    def setUp(self):
        self.rows = [('SYN-1','Pattern A',1.),('SYN-2','Pattern A',3.),
                     ('SYN-3','Pattern B',5.),('SYN-4','Pattern B',7.)]

    def test_contrast(self):
        r = compare(self.rows)
        self.assertEqual(r.difference,4)
        self.assertIsNone(r.interval)
        self.assertGreater(r.hedges_g,0)

    def test_bootstrap(self):
        rows = bootstrap_fixture()
        r = compare(rows,replicates=1000)
        self.assertEqual(r.difference,3)
        self.assertEqual(r.replicates,1000)
        self.assertEqual(r,compare(reversed(rows),replicates=1000))
        self.assertLess(r.interval[0],3)
        self.assertGreater(r.interval[1],3)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            compare(self.rows+self.rows[:1])

    def test_missing(self):
        r=compare(self.rows+[('SYN-5','Pattern B',None)])
        self.assertEqual(r.counts[1],(3,2,1))

    def test_coverage(self):
        rows=[(*r,c) for r,c in zip(self.rows,[.8,1,1,1])]
        a,b=coverage_sweep(rows,(0,1))
        self.assertEqual(a.difference,4)
        self.assertEqual(b.difference,3)
        self.assertEqual(b.counts[0],(2,1,1))

    def test_influence(self):
        self.assertEqual(len(leave_one_out(self.rows)),4)
        stressed,base=outlier_stress(self.rows,2)
        self.assertEqual(base,4)
        self.assertEqual(len(stressed),4)

    def test_invalid_coverage(self):
        with self.assertRaises(ValueError):
            coverage_sweep([(*self.rows[0],1.1)])


if __name__ == '__main__':
    unittest.main()
