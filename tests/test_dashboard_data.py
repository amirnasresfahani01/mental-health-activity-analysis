import unittest
from statistics import mean
from src.dashboard_data import build_demo, select_views, overview, PARTICIPANTS, DAYS

class DashboardDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.views = build_demo()

    def test_deterministic(self):
        self.assertEqual(self.views, build_demo())

    def test_unique_synthetic_ids(self):
        self.assertEqual(len({v.identifier for v in self.views}), PARTICIPANTS)
        self.assertTrue(all(v.identifier.startswith('SYN-') for v in self.views))

    def test_scheduled_denominator(self):
        for v in self.views:
            self.assertEqual(v.expected_minutes, DAYS*1440)
            self.assertEqual(v.observed_minutes, sum(n for _,n,_ in v.daily))
            self.assertEqual(v.observed_minutes, sum(n for _,_,n in v.hourly))
            self.assertEqual(v.complete_days, sum(n==1440 for _,n,_ in v.daily))

    def test_full_absent_day(self):
        v = self.views[0]
        self.assertEqual(v.daily[3][1:], (0, None))
        self.assertTrue(all(y is None and n == 0 for _,y,n in v.hourly[72:96]))

    def test_zeros_are_not_missing(self):
        self.assertGreater(self.views[0].zero_fraction, 0)
        self.assertGreater(self.views[0].coverage, 0)

    def test_ineligible_summary(self):
        self.assertEqual(self.views[-1].complete_days, 0)
        self.assertIsNone(self.views[-1].mean_activity)
        self.assertEqual(overview(self.views)['eligible'], PARTICIPANTS-1)

    def test_equal_participant_weight(self):
        self.assertEqual(overview(self.views)['mean_activity'], mean(v.mean_activity for v in self.views if v.mean_activity is not None))

    def test_filter(self):
        a = select_views(self.views, 'Pattern A', .95)
        self.assertTrue(a)
        self.assertTrue(all(v.cohort == 'Pattern A' and v.coverage >= .95 for v in a))
        self.assertEqual(select_views(self.views, 'Pattern A', 1), tuple(v for v in self.views if v.cohort=='Pattern A' and v.coverage==1))

    def test_empty(self):
        result = overview(())
        self.assertEqual(result['participants'], 0)
        self.assertIsNone(result['coverage'])
        self.assertIsNone(result['mean_activity'])

    def test_invalid_filter(self):
        for c, m in [('invalid', 0), ('All', -1), ('All', 2)]:
            with self.assertRaises(ValueError):
                select_views(self.views, c, m)

if __name__ == '__main__':
    unittest.main()
