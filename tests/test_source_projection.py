from io import StringIO
import unittest

from src.source_projection import project_timestamps
from src.feasibility_coverage import assess_coverage


HEADER = "timestamp,date,activity\n"
ROW = "2030-01-01 00:00:00,2030-01-01,"
NEXT = "2030-01-03 00:00:00,2030-01-03,"


class SourceProjectionTests(unittest.TestCase):
    def test_activity_values_do_not_change_projection(self):
        for value in ("0", "999999", "", "invalid", '"a,b"', '"a\nb"'):
            result = project_timestamps(StringIO(HEADER + ROW + value + "\n"))
            self.assertEqual(result.read(), "timestamp,date\n" + ROW[:-1] + "\n")

    def test_coverage_integration(self):
        source = StringIO(HEADER + ROW + "12\n" + NEXT + "34\n")
        result = assess_coverage(project_timestamps(source), window_days=1)
        self.assertEqual(result.observed_minutes, 2)
        self.assertEqual(result.absent_interior_dates, 1)
        self.assertFalse(result.primary_eligible)

    def test_invalid_headers_and_width(self):
        for text in ("", "timestamp,date\n", HEADER + ROW + "1,2\n",
                     HEADER + ROW[:-1] + "\n"):
            with self.assertRaises(ValueError):
                project_timestamps(StringIO(text))

    def test_invalid_timestamps_and_late_errors(self):
        for body in ("", ROW + "1\n" + ROW + "2\n",
                     NEXT + "1\n" + ROW + "2\n",
                     ROW + "1\ninvalid,date,2\n",
                     ROW + "1\n" + NEXT + '"unterminated'):
            with self.assertRaises(ValueError):
                project_timestamps(StringIO(HEADER + body))

    def test_no_outcome_leak_in_error(self):
        with self.assertRaises(ValueError) as caught:
            project_timestamps(StringIO(HEADER + "invalid,date,PRIVATE_SENTINEL\n"))
        self.assertNotIn("PRIVATE_SENTINEL", str(caught.exception))
