import io
import unittest
from datetime import datetime, timedelta
from src.activity_csv import CSVValidationError
from src.participant_summary import (
    summarize_coverage_sensitivity, summarize_group, summarize_participant,
)


def recording(days):
    """days: tuples of day offset, minute count and synthetic activity."""
    origin = datetime(2026, 1, 1)
    stream = io.StringIO('timestamp,date,activity\n')
    stream.seek(0, 2)
    for day, count, value in days:
        for minute in range(count):
            stamp = origin + timedelta(days=day, minutes=minute)
            stream.write(f'{stamp.isoformat(sep=" ")},{stamp.date()},{value}\n')
    stream.seek(0)
    return stream


class ParticipantTests(unittest.TestCase):
    def test_complete_day(self):
        s = summarize_participant(recording([(0, 1440, 40)]))
        self.assertEqual((s.complete_days, s.included_minutes, s.mean_activity), (1, 1440, 40))

    def test_partial_day_excluded(self):
        s = summarize_participant(recording([(0, 1440, 40), (1, 100, 999)]))
        self.assertEqual((s.observed_days, s.incomplete_days, s.observed_minutes, s.mean_activity), (2, 1, 1540, 40))

    def test_absent_day(self):
        s = summarize_participant(recording([(0, 1440, 20), (2, 1440, 60)]))
        self.assertEqual((s.absent_calendar_days, s.complete_days, s.mean_activity), (1, 2, 40))

    def test_no_complete_day(self):
        s = summarize_participant(recording([(0, 1439, 20)]))
        self.assertEqual(s.included_minutes, 0)
        self.assertIsNone(s.mean_activity)
        self.assertIsNone(s.zero_fraction)

    def test_zero_is_valid(self):
        s = summarize_participant(recording([(0, 1440, 0)]))
        self.assertEqual((s.mean_activity, s.zero_fraction), (0, 1))

    def test_mixed_zero_days(self):
        s = summarize_participant(recording([(0, 1440, 0), (1, 1440, 100)]))
        self.assertEqual((s.mean_activity, s.zero_fraction), (50, .5))

    def test_late_invalid_row_rejects_all(self):
        stream = recording([(0, 1440, 50)])
        stream.seek(0, 2)
        stream.write('invalid,invalid,0\n')
        stream.seek(0)
        with self.assertRaises(CSVValidationError):
            summarize_participant(stream)

    def test_minimum_complete_days_retains_coverage_and_excludes_from_group(self):
        summary = summarize_participant(
            recording([(0, 1440, 20), (1, 120, 80)]), minimum_complete_days=2
        )
        self.assertEqual((summary.complete_days, summary.included_minutes), (1, 1440))
        self.assertIsNone(summary.mean_activity)
        self.assertIsNone(summary.zero_fraction)
        self.assertEqual(summarize_group([("synthetic-a", summary)]).participants_excluded, 1)

    def test_exact_minimum_complete_days_is_eligible(self):
        summary = summarize_participant(
            recording([(0, 1440, 0), (1, 1440, 40)]), minimum_complete_days=2
        )
        self.assertEqual((summary.mean_activity, summary.zero_fraction), (20, 0.5))

    def test_minimum_complete_days_must_be_a_positive_integer(self):
        for value in (0, -1, True, 1.5):
            with self.subTest(value=value), self.assertRaises(ValueError):
                summarize_participant(recording([]), minimum_complete_days=value)

    def test_coverage_sensitivity_excludes_both_partial_boundaries(self):
        days = [(0, 1300, 90), (1, 1440, 20), (2, 1296, 0), (3, 1300, 90)]
        strict = summarize_participant(recording(days))
        relaxed = summarize_coverage_sensitivity(recording(days))
        self.assertEqual((strict.included_minutes, strict.mean_activity), (1440, 20))
        self.assertEqual((relaxed.complete_days, relaxed.incomplete_days), (1, 3))
        self.assertEqual(relaxed.included_minutes, 2736)
        self.assertAlmostEqual(relaxed.mean_activity, 28800 / 2736)
        self.assertAlmostEqual(relaxed.zero_fraction, 1296 / 2736)

    def test_below_threshold_and_late_invalid_row_are_handled(self):
        days = [(0, 1, 10), (1, 1295, 50), (3, 1440, 10)]
        coverage = summarize_coverage_sensitivity(recording(days), minimum_eligible_days=2)
        self.assertEqual((coverage.absent_calendar_days, coverage.included_minutes), (1, 1440))
        self.assertIsNone(coverage.mean_activity)
        stream = recording(days)
        stream.seek(0, 2)
        stream.write("invalid,invalid,0\n")
        stream.seek(0)
        with self.assertRaises(CSVValidationError):
            summarize_coverage_sensitivity(stream)

    def test_coverage_sensitivity_validates_thresholds_and_empty_recording(self):
        for kwargs in ({"minimum_day_minutes": 1441}, {"minimum_day_minutes": True},
                       {"minimum_eligible_days": 0}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                summarize_coverage_sensitivity(recording([]), **kwargs)
        with self.assertRaises(CSVValidationError):
            summarize_coverage_sensitivity(recording([]))

    def test_complete_boundaries_and_partial_day_can_meet_eligible_day_minimum(self):
        days = [(0, 1440, 4), (1, 1296, 4), (2, 1440, 4)]
        summary = summarize_coverage_sensitivity(recording(days), minimum_eligible_days=3)
        self.assertEqual((summary.included_minutes, summary.mean_activity), (4176, 4))

    def test_equal_participant_weighting(self):
        a = summarize_participant(recording([(0, 1440, 10)]))
        b = summarize_participant(recording([(0, 1440, 90), (1, 1440, 90), (2, 1440, 90)]))
        self.assertEqual(summarize_group([('synthetic-a', a), ('synthetic-b', b)]).participant_mean_activity, 50)
        self.assertEqual((a.mean_activity*a.included_minutes+b.mean_activity*b.included_minutes)/(a.included_minutes+b.included_minutes), 70)

    def test_exclusion_and_empty_group(self):
        a = summarize_participant(recording([(0, 1, 10)]))
        g = summarize_group([('synthetic-a', a)])
        self.assertEqual((g.participants_received, g.participants_included, g.participants_excluded), (1, 0, 1))
        self.assertIsNone(g.participant_mean_activity)
        self.assertIsNone(summarize_group([]).participant_mean_activity)

    def test_duplicate_id(self):
        a = summarize_participant(recording([(0, 1440, 1)]))
        with self.assertRaises(ValueError):
            summarize_group([('synthetic-a', a), ('synthetic-a', a)])

    def test_blank_id(self):
        a = summarize_participant(recording([(0, 1440, 1)]))
        with self.assertRaises(ValueError):
            summarize_group([(' ', a)])
