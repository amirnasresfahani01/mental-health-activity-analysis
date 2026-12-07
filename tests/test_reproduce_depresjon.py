import importlib.util
import io
import unittest


@unittest.skipUnless(importlib.util.find_spec("pandas") and importlib.util.find_spec("numpy"),
                     "requires the locked pandas and NumPy environment")
class ReproductionTests(unittest.TestCase):
    def test_clock_pattern_and_partial_boundaries(self):
        from datetime import date, datetime, time, timedelta
        from src.reproduce_depresjon import daily_totals, retained_summary

        rows = ["timestamp,date,activity\n"]
        for day, stop, value in [(date(2024, 3, 30), 1300, 90), (date(2024, 3, 31), 1440, 80),
                                 (date(2024, 4, 1), 1296, 0), (date(2024, 4, 2), 1440, 20)]:
            for minute in range(stop):
                if day == date(2024, 3, 31) and 120 <= minute < 180:
                    continue
                stamp = datetime.combine(day, time()) + timedelta(minutes=minute)
                rows.append(f"{stamp.isoformat(sep=' ')},{day},{value}\n")
        days = daily_totals(io.StringIO("".join(rows)))
        self.assertEqual(int(days.flagged.sum()), 1)
        self.assertEqual(retained_summary(days, 1440, 1), (20, 1, 1440))
        mean, count, minutes = retained_summary(days, 1296, 2)
        self.assertEqual((count, minutes), (2, 2736))
        self.assertAlmostEqual(mean, 28800 / 2736)
        self.assertIsNone(retained_summary(days, 1440, 7))

    def test_duplicate_timestamp_rejected(self):
        from src.reproduce_depresjon import daily_totals

        row = "2024-01-01 01:00:00,2024-01-01,0\n"
        with self.assertRaises(ValueError):
            daily_totals(io.StringIO("timestamp,date,activity\n" + row + row))

    def test_bootstrap_and_effect_agree_on_synthetic_groups(self):
        from src.group_comparison import compare_groups
        from src.participant_summary import ParticipantSummary
        from src.reproduce_depresjon import compare

        x, y = list(range(10)), list(range(4, 14))
        audit = compare({"condition": [(v, 1, 1440) for v in x], "control": [(v, 1, 1440) for v in y]},
                        {"condition": 10, "control": 10})
        def cohort(values, prefix):
            return [(f"{prefix}-{i}", ParticipantSummary(1, 0, 1, 0, 1440, 1440, v, 0))
                    for i, v in enumerate(values)]

        reference = compare_groups(cohort(x, "a"), cohort(y, "b"))
        self.assertEqual(audit["mean_difference"], reference.mean_difference)
        self.assertAlmostEqual(audit["hedges_g"], reference.hedges_g)
        for actual, expected in zip(audit["bootstrap_ci_95"], reference.bootstrap_ci_95, strict=True):
            self.assertAlmostEqual(actual, expected)
