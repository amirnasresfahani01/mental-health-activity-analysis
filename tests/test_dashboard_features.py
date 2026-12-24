import importlib.util
import unittest
from types import SimpleNamespace
from src.dashboard_features import FEATURES, describe_features


def fixture(complete=0, contiguous=0, **values):
    data = dict.fromkeys((f[0] for f in FEATURES))
    data.update(values)
    return SimpleNamespace(observed_days=7, complete_days=complete,
                           contiguous_complete_days=contiguous, **data)

class FeaturePresentationTests(unittest.TestCase):
    def test_missing_not_zero(self):
        self.assertTrue(all(c.value is None and c.status.startswith('Insufficient') for c in describe_features(fixture())))
    def test_zero_available(self):
        self.assertEqual(describe_features(fixture(1,1,mean_activity=0))[0].status, 'Available')
    def test_undefined_eligible(self):
        self.assertEqual(describe_features(fixture(3,3))[-1].status, 'Undefined')
    def test_fft_requires_contiguous_days(self):
        self.assertEqual(describe_features(fixture(5,2))[-1].status, 'Insufficient complete days')
    def test_reject_ineligible_value(self):
        with self.assertRaises(ValueError): describe_features(fixture(5,2,dominant_period_hours=24))
    def test_reject_nonfinite(self):
        with self.assertRaises(ValueError): describe_features(fixture(3,3,acf_24h=float('nan')))
    def test_reject_bad_counts(self):
        with self.assertRaises(ValueError): describe_features(fixture(2,3))


@unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
class UpstreamIntegrationTests(unittest.TestCase):
    def test_fixed_cohort_reference_parity(self):
        from src.dashboard_features import build_feature_demo
        from src.dashboard_data import build_demo
        results = build_feature_demo()
        self.assertEqual(len(results), 12)
        for view in build_demo():
            r = results[view.identifier]
            self.assertEqual(r.complete_days, view.complete_days)
            self.assertEqual(r.mean_activity, view.mean_activity)
        self.assertIsNone(results['SYN-012'].m10)
        self.assertIsNone(results['SYN-012'].dominant_period_hours)
