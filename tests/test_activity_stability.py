import io
import unittest
from datetime import datetime, timedelta

from src.activity_csv import CSVValidationError
from src.activity_stability import extract_stability


def recording(days):
    lines = ["timestamp,date,activity\n"]
    for offset, minutes, value in days:
        start = datetime(2024, 1, 1) + timedelta(days=offset)
        for i in range(minutes):
            stamp = start + timedelta(minutes=i)
            lines.append(f"{stamp:%Y-%m-%d %H:%M:%S},{stamp:%Y-%m-%d},{value(stamp)}\n")
    return io.StringIO("".join(lines))


class StabilityTests(unittest.TestCase):
    def test_repeated_alternating_profile(self):
        r = extract_stability(recording([(d, 1440, lambda t: t.hour % 2) for d in range(2)]))
        self.assertAlmostEqual(r.interdaily_stability, 1)
        self.assertAlmostEqual(r.intradaily_variability, 4)

    def test_opposite_profiles(self):
        r = extract_stability(recording([(0, 1440, lambda t: t.hour % 2),
                                         (1, 1440, lambda t: 1 - t.hour % 2)]))
        self.assertAlmostEqual(r.interdaily_stability, 0)
        self.assertAlmostEqual(r.intradaily_variability, 4 * 46 / 47)

    def test_missing_day_does_not_bridge(self):
        r = extract_stability(recording([(d, 1440, lambda t: t.hour) for d in (0, 2)]))
        self.assertEqual((r.complete_days, r.contiguous_complete_days), (2, 1))
        self.assertIsNone(r.intradaily_variability)

    def test_partial_day_breaks_run_and_earliest_tie(self):
        r = extract_stability(recording([(0, 1440, lambda t: t.hour % 2),
                                         (1, 1440, lambda t: t.hour % 2),
                                         (2, 100, lambda t: 99),
                                         (3, 1440, lambda t: 8),
                                         (4, 1440, lambda t: 8)]))
        self.assertEqual((r.observed_days, r.complete_days, r.contiguous_complete_days), (5, 4, 2))
        self.assertAlmostEqual(r.interdaily_stability, 1)

    def test_constant_profiles_undefined(self):
        for v in (0, 7):
            r = extract_stability(recording([(d, 1440, lambda t: v) for d in range(2)]))
            self.assertIsNone(r.interdaily_stability)
            self.assertIsNone(r.intradaily_variability)

    def test_invalid_threshold_and_late_invalid_row(self):
        for value in (1, True, 2.5):
            with self.assertRaises(ValueError):
                extract_stability(io.StringIO(""), minimum_days=value)
        stream = recording([(0, 1440, lambda t: 1)])
        with self.assertRaises(CSVValidationError):
            extract_stability(io.StringIO(stream.getvalue() + "bad,row,0\n"))
