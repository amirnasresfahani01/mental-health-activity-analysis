from datetime import datetime, timedelta
from io import StringIO
import unittest

from src.feasibility_coverage import assess_coverage


def projection(days):
    start = datetime(2030, 1, 1)
    lines = ["timestamp,date"]
    for offset, minutes in days:
        for i in range(minutes):
            stamp = start + timedelta(days=offset, minutes=i)
            lines.append(f"{stamp.isoformat(sep=' ')},{stamp.date().isoformat()}")
    return StringIO("\n".join(lines) + "\n")


class CoverageTests(unittest.TestCase):
    def test_calendar_gap_cannot_be_replaced(self):
        result = assess_coverage(projection([(0, 1440), (2, 1440)]),
                                 window_days=2)
        self.assertEqual(result.observed_minutes, 2880)
        self.assertEqual(result.calendar_span_days, 3)
        self.assertEqual(result.absent_interior_dates, 1)
        self.assertEqual(result.complete_dates, 2)
        self.assertEqual(result.window_complete_dates, 1)
        self.assertFalse(result.window_eligible)

    def test_relaxed_interior_not_boundary(self):
        result = assess_coverage(
            projection([(0, 1296), (1, 1295), (2, 1296), (3, 1440),
                        (4, 1296)]), window_days=1)
        self.assertEqual(result.relaxed_eligible_dates, 2)
        self.assertEqual(result.partial_boundary_dates, 2)
        self.assertTrue(result.primary_eligible)
        self.assertTrue(result.window_eligible)
        self.assertFalse(result.seven_day_eligible)

    def test_seven_complete_days(self):
        result = assess_coverage(projection([(i, 1440) for i in range(7)]),
                                 window_days=7)
        self.assertTrue(result.seven_day_eligible)
        self.assertTrue(result.window_eligible)
        self.assertEqual(result.partial_boundary_dates, 0)
        self.assertEqual(result.observed_dates, 7)

    def test_no_complete_day(self):
        result = assess_coverage(projection([(0, 1300)]), window_days=1)
        self.assertFalse(result.primary_eligible)
        self.assertFalse(result.window_eligible)
        self.assertEqual(result.partial_boundary_dates, 1)
        self.assertEqual(result.relaxed_eligible_dates, 0)

    def test_invalid_window_and_late_error(self):
        for value in (0, -1, True, 1.5):
            with self.assertRaises(ValueError):
                assess_coverage(projection([(0, 1)]), window_days=value)
        stream = projection([(0, 1440)])
        stream.seek(0, 2)
        stream.write("invalid,date\n")
        stream.seek(0)
        with self.assertRaises(ValueError):
            assess_coverage(stream, window_days=1)

    def test_huge_window_does_not_require_calendar_expansion(self):
        result = assess_coverage(projection([(0, 1440)]),
                                 window_days=10**12)
        self.assertFalse(result.window_eligible)
        self.assertEqual(result.window_complete_dates, 1)
