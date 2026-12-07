import io
import unittest
from datetime import datetime, timedelta

from src.activity_csv import CSVValidationError
from src.hourly_features import extract_hourly_features


def recording(days):
    lines = ["timestamp,date,activity\n"]
    for offset, minutes, value in days:
        start = datetime(2024, 1, 1) + timedelta(days=offset)
        for i in range(minutes):
            stamp = start + timedelta(minutes=i)
            lines.append(f"{stamp:%Y-%m-%d %H:%M:%S},{stamp:%Y-%m-%d},{value(stamp)}\n")
    return io.StringIO("".join(lines))


class HourlyFeatureTests(unittest.TestCase):
    def test_known_hourly_profile(self):
        r = extract_hourly_features(recording([(0, 1440, lambda t: t.hour)]))
        self.assertEqual(r.hourly_mean, tuple(range(24)))
        self.assertEqual(r.hourly_zero_fraction, (1.0,) + (0.0,) * 23)
        self.assertEqual(r.mean_activity, 11.5)

    def test_multiple_complete_days(self):
        r = extract_hourly_features(recording([(0, 1440, lambda t: 0),
                                               (1, 1440, lambda t: 20)]))
        self.assertEqual(r.hourly_mean, (10.0,) * 24)
        self.assertEqual(r.hourly_zero_fraction, (.5,) * 24)
        self.assertEqual(r.included_minutes, 2880)

    def test_partial_and_absent_days(self):
        r = extract_hourly_features(recording([(0, 60, lambda t: 100),
                                               (2, 1440, lambda t: 2),
                                               (3, 1439, lambda t: 100)]))
        self.assertEqual((r.observed_days, r.complete_days, r.absent_days), (3, 1, 1))
        self.assertEqual(r.hourly_mean, (2.0,) * 24)

    def test_insufficient_coverage(self):
        r = extract_hourly_features(recording([(0, 1440, lambda t: 3)]),
                                    minimum_complete_days=2)
        self.assertIsNone(r.hourly_mean)
        self.assertIsNone(r.hourly_zero_fraction)
        self.assertIsNone(r.mean_activity)
        self.assertEqual(r.complete_days, 1)

    def test_late_invalid_row_rejected(self):
        stream = recording([(0, 1440, lambda t: 1)])
        stream = io.StringIO(stream.getvalue() + "invalid,row,0\n")
        with self.assertRaises(CSVValidationError):
            extract_hourly_features(stream)

    def test_invalid_threshold(self):
        for value in (0, -1, True, 1.5):
            with self.subTest(value=value), self.assertRaises(ValueError):
                extract_hourly_features(io.StringIO(""), minimum_complete_days=value)
