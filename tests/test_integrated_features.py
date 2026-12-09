import io
import importlib.util
import unittest
from dataclasses import asdict

from test_activity_stability import recording
from src.activity_csv import CSVValidationError
from src.integrated_features import extract_features


@unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy environment")
class IntegratedFeatureTests(unittest.TestCase):
    def test_alternating_profile(self):
        r = extract_features(recording([(d, 1440, lambda t: 200 if t.hour % 2 else 20) for d in range(3)]))
        self.assertEqual((r.complete_days, r.contiguous_complete_days, r.included_minutes), (3, 3, 4320))
        self.assertAlmostEqual(r.mean_activity, 110)
        self.assertAlmostEqual(r.interdaily_stability, 1)
        self.assertAlmostEqual(r.intradaily_variability, 4)
        self.assertAlmostEqual(r.acf_1h, -71/72)
        self.assertAlmostEqual(r.acf_24h, 2/3)
        self.assertEqual(r.dominant_period_hours, 2)
        self.assertAlmostEqual(r.daily_bin_power_fraction, 0)
        self.assertEqual(len(asdict(r)), 15)

    def test_disconnected_days_preserve_descriptive_features(self):
        r = extract_features(recording([(d, 1440, lambda t: t.hour) for d in (0, 2, 4)]))
        self.assertEqual((r.complete_days, r.contiguous_complete_days), (3, 1))
        self.assertAlmostEqual(r.mean_activity, 11.5)
        self.assertIsNone(r.interdaily_stability)
        self.assertIsNone(r.acf_1h)
        self.assertIsNone(r.dominant_period_hours)

    def test_incomplete_recording(self):
        r = extract_features(recording([(0, 100, lambda t: 9)]))
        self.assertEqual(r.included_minutes, 0)
        self.assertTrue(all(v is None for v in list(asdict(r).values())[4:]))

    def test_two_day_threshold(self):
        r = extract_features(recording([(d, 1440, lambda t: t.hour % 2) for d in range(2)]))
        self.assertAlmostEqual(r.acf_1h, -47/48)
        self.assertIsNone(r.dominant_period_hours)

    def test_stream_position_restored(self):
        stream = recording([(0, 1440, lambda t: 1)])
        self.assertEqual(stream.tell(), 0)
        extract_features(stream)
        self.assertEqual(stream.tell(), 0)
        broken = io.StringIO(stream.getvalue() + "bad,row,0\n")
        with self.assertRaises(CSVValidationError):
            extract_features(broken)
        self.assertEqual(broken.tell(), 0)

    def test_nonseekable_rejected(self):
        class NonSeekable(io.StringIO):
            def seekable(self):
                return False
        with self.assertRaises(ValueError):
            extract_features(NonSeekable(""))
