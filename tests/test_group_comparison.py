import math
import unittest
from src.group_comparison import compare_groups, _quantile
from src.participant_summary import ParticipantSummary
from examples.synthetic_comparison import run_demo


def sample(values, prefix):
    return [(f'{prefix}{i}', ParticipantSummary(1,0,1,0,1440,1440,v,0) if v is not None
             else ParticipantSummary(1,0,0,1,1,0,None,None)) for i,v in enumerate(values)]


class GroupComparisonTests(unittest.TestCase):
    def compare(self, a, b, **kwargs):
        return compare_groups(sample(a,'a'), sample(b,'b'), **kwargs)

    def test_direction_and_sample_sd(self):
        r=self.compare([1,3],[3,5])
        self.assertEqual(r.mean_difference,-2)
        self.assertAlmostEqual(r.condition.sample_sd,math.sqrt(2))
        # df=2, exact correction Gamma(1)/Gamma(.5)=1/sqrt(pi).
        self.assertAlmostEqual(r.hedges_g,-math.sqrt(2/math.pi))

    def test_excluded_count(self):
        r=self.compare([None,1,3],[2,4])
        self.assertEqual((r.condition.received,r.condition.included,r.condition.excluded),(3,2,1))
        self.assertEqual(r.mean_difference,-1)

    def test_empty_group(self):
        r=self.compare([None],[1,2])
        self.assertIsNone(r.mean_difference)
        self.assertIsNone(r.hedges_g)
        self.assertIsNone(r.bootstrap_ci_95)

    def test_singleton(self):
        r=self.compare([2],[1,3])
        self.assertEqual(r.mean_difference,0)
        self.assertIsNone(r.condition.sample_sd)
        self.assertIsNone(r.hedges_g)

    def test_zero_pooled_variance(self):
        r=self.compare([1]*12,[2]*12)
        self.assertIsNone(r.hedges_g)
        self.assertIsNone(r.bootstrap_ci_95)
        self.assertEqual(r.bootstrap_replicates,0)

    def test_one_constant_group(self):
        r=self.compare([1]*10,list(range(10)),replicates=1000)
        self.assertIsNotNone(r.hedges_g)
        self.assertIsNotNone(r.bootstrap_ci_95)

    def test_duplicate_between_groups_even_if_excluded(self):
        with self.assertRaises(ValueError):
            compare_groups(sample([None],'same'),sample([4],'same'))

    def test_duplicate_within_group(self):
        a=sample([2],'a')
        with self.assertRaises(ValueError):
            compare_groups(a+a, sample([4],'b'))

    def test_bad_identifier(self):
        _, s=sample([2],'a')[0]
        for name in ('', ' ', ' a', None):
            with self.subTest(name=name),self.assertRaises(ValueError):
                compare_groups([(name,s)],sample([3],'b'))

    def test_bad_means(self):
        for value in (float('nan'),float('inf'),-1,True,'3'):
            with self.subTest(value=value),self.assertRaises(ValueError):
                self.compare([value],[1])

    def test_small_sample_guard(self):
        r=self.compare(list(range(9)),list(range(10)))
        self.assertIsNone(r.bootstrap_ci_95)
        self.assertEqual(r.bootstrap_replicates,0)

    def test_seed_and_order(self):
        a=list(range(12)); b=list(range(5,17))
        r=self.compare(a,b,replicates=1000,seed=8)
        s=self.compare(a[::-1],b[::-1],replicates=1000,seed=8)
        self.assertEqual(r,s)
        self.assertEqual(r.bootstrap_replicates,1000)
        self.assertLess(r.bootstrap_ci_95[0],r.bootstrap_ci_95[1])

    def test_quantile(self):
        self.assertEqual(_quantile([0,10],.25),2.5)

    def test_bad_settings(self):
        for kwargs in ({'replicates':999},{'replicates':100001},{'replicates':1000.0},{'seed':True}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.compare([1],[2],**kwargs)

    def test_end_to_end(self):
        r=run_demo()
        self.assertEqual(r['data_kind'],'synthetic_only')
        self.assertEqual(r['recordings'],24)
        self.assertEqual(r['observed_minutes'],60480)
        self.assertEqual(r['comparison']['mean_difference'],-20)
        self.assertTrue(r['comparison']['bootstrap_ci_95'][1]<0)


if __name__=='__main__':
    unittest.main()
