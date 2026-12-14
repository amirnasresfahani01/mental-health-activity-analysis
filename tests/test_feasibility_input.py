from datetime import datetime
from io import StringIO
import unittest

from src.feasibility_input import iter_timestamps, validate_metadata_input
from src.metadata_audit import FieldPolicy


class FeasibilityInputTests(unittest.TestCase):
    def test_calendar_gap_preserved(self):
        stream = StringIO("timestamp,date\n2030-01-01 00:00:00,2030-01-01\n"
                          "2030-01-03 00:00:00,2030-01-03\n")
        self.assertEqual(list(iter_timestamps(stream)),
                         [datetime(2030, 1, 1), datetime(2030, 1, 3)])

    def test_outcome_column_rejected(self):
        for text in ("timestamp,date,activity\n", "timestamp,date\n"
                     "2030-01-01 00:00:00,2030-01-01,99\n"):
            with self.assertRaises(ValueError):
                list(iter_timestamps(StringIO(text)))

    def test_invalid_calendar_and_alignment(self):
        for stamp, day in (("2030-02-30 00:00:00", "2030-02-30"),
                           ("2030-01-01 00:00:01", "2030-01-01"),
                           ("2030-01-01 00:00:00", "2030-01-02")):
            with self.assertRaises(ValueError):
                list(iter_timestamps(StringIO(f"timestamp,date\n{stamp},{day}\n")))

    def test_duplicate_unordered_and_empty(self):
        a = "2030-01-01 00:00:00,2030-01-01\n"
        b = "2030-01-02 00:00:00,2030-01-02\n"
        for body in ("", a + a, b + a):
            with self.assertRaises(ValueError):
                list(iter_timestamps(StringIO("timestamp,date\n" + body)))

    def test_metadata_boundary(self):
        membership = {"fake-a": "condition", "fake-b": "control"}
        policies = {"age": FieldPolicy(frozenset({"X"}), frozenset({""}))}
        rows = [{"number": key, "age": "X"} for key in membership]
        result = validate_metadata_input(rows, membership=membership, policies=policies)
        self.assertEqual(result["classification"], "private_metadata_audit")
        for bad in ([dict(rows[0], activity="9"), rows[1]],
                    [dict(rows[0], age=" X"), rows[1]],
                    [dict(rows[0], age="Y"), rows[1]],
                    [rows[0], rows[0]], rows[:1]):
            with self.assertRaises(ValueError):
                validate_metadata_input(bad, membership=membership, policies=policies)
