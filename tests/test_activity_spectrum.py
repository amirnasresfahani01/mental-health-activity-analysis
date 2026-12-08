import io
import importlib.util
import math
import unittest

from test_activity_stability import recording
from src.activity_csv import CSVValidationError
from src.activity_spectrum import extract_spectrum


@unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy environment")
class SpectrumTests(unittest.TestCase):
    def test_daily_sinusoid(self):
        r = extract_spectrum(recording([(d, 1440, lambda t: round(1000 + 500 * math.cos(2 * math.pi * t.hour / 24))) for d in range(3)]))
        self.assertAlmostEqual(r.dominant_period_hours, 24)
        self.assertGreater(r.daily_bin_power_fraction, .99999)

    def test_nyquist_alternation(self):
        r = extract_spectrum(recording([(d, 1440, lambda t: t.hour % 2) for d in range(3)]))
        self.assertAlmostEqual(r.dominant_period_hours, 2)
        self.assertAlmostEqual(r.daily_bin_power_fraction, 0)

    def test_mixed_daily_and_nyquist_power(self):
        # Daily component variance ~ A^2/2; Nyquist variance B^2.
        r = extract_spectrum(recording([(d, 1440, lambda t: round(1000 + 400 * math.cos(2 * math.pi * t.hour / 24)) + 100 * (-1)**t.hour) for d in range(3)]))
        self.assertAlmostEqual(r.dominant_period_hours, 24)
        self.assertAlmostEqual(r.daily_bin_power_fraction, 8/9, delta=.002)

    def test_constant_and_short_recording(self):
        for days, v in ((3, 0), (3, 7), (2, 1)):
            r = extract_spectrum(recording([(d, 1440, lambda t: v) for d in range(days)]))
            self.assertIsNone(r.dominant_period_hours)
            self.assertIsNone(r.daily_bin_power_fraction)

    def test_gap_not_bridged(self):
        r = extract_spectrum(recording([(d, 1440, lambda t: t.hour) for d in (0, 1, 3)]))
        self.assertEqual((r.complete_days, r.contiguous_complete_days), (3, 2))
        self.assertIsNone(r.dominant_period_hours)

    def test_validation(self):
        for threshold in (1, True, 2.5):
            with self.assertRaises(ValueError):
                extract_spectrum(io.StringIO(""), minimum_days=threshold)
        with self.assertRaises(CSVValidationError):
            extract_spectrum(io.StringIO("timestamp,date,activity\nbad,row,0\n"))
