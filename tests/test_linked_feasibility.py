from datetime import datetime, timedelta
from io import StringIO
import unittest

from src.linked_feasibility import assess_linked_feasibility
from src.metadata_audit import FieldPolicy


def stream(complete=True):
    start = datetime(2030, 1, 1)
    lines = ["timestamp,date"]
    for i in range(1440 if complete else 1):
        t = start + timedelta(minutes=i)
        lines.append(f"{t.isoformat(sep=' ')},{t.date().isoformat()}")
    return StringIO("\n".join(lines) + "\n")


class LinkedFeasibilityTests(unittest.TestCase):
    def setUp(self):
        self.membership = {f"fake-{g}-{i}": g
                           for g in ("condition", "control") for i in range(4)}
        self.rows = [{"number": k, "age": "X" if k.endswith(("0", "1")) else "Y"}
                     for k in self.membership]
        self.options = dict(membership=self.membership,
                            policies={"age": FieldPolicy(frozenset({"X", "Y"}),
                                                         frozenset({""}))},
                            references={"age": "X"}, window_days=2,
                            minimum_per_group=2, minimum_residual_df=1,
                            minimum_per_shared_stratum=1)

    def inputs(self, excluded=()):
        return [(k, stream(k not in excluded)) for k in self.membership]

    def test_pass_and_private_output(self):
        result = assess_linked_feasibility(self.inputs(), self.rows, **self.options)
        self.assertTrue(result["passes_screening"])
        self.assertFalse(result["publication_authorized"])
        self.assertEqual(result["design"]["design_rank"], 3)
        self.assertEqual(result["design"]["residual_df"], 5)
        self.assertEqual(result["coverage"]["condition"]["window_eligible"], 0)
        self.assertNotIn("fake-", repr(result))

    def test_primary_subset_only(self):
        result = assess_linked_feasibility(
            self.inputs(["fake-condition-0"]), self.rows, **self.options)
        self.assertEqual(result["design"]["complete_cases"]["condition"], 3)
        self.assertEqual(result["coverage"]["condition"]["recordings"], 4)

    def test_missing_eligible_cohort_blocks(self):
        result = assess_linked_feasibility(
            self.inputs([k for k in self.membership if "condition" in k]),
            self.rows, **self.options)
        self.assertIsNone(result["design"])
        self.assertEqual(result["reasons"], ["missing_eligible_cohort"])
        self.assertFalse(result["passes_screening"])

    def test_duplicate_missing_and_unknown_recordings(self):
        for inputs in (self.inputs()[:-1],
                       self.inputs() + [("fake-control-0", stream())],
                       self.inputs() + [("unknown", stream())]):
            with self.assertRaises(ValueError):
                assess_linked_feasibility(inputs, self.rows, **self.options)

    def test_excluded_metadata_still_validated(self):
        rows = [dict(row) for row in self.rows]
        rows[0]["age"] = "unknown"
        with self.assertRaises(ValueError):
            assess_linked_feasibility(self.inputs([rows[0]["number"]]),
                                      rows, **self.options)

    def test_outcome_columns_and_invalid_thresholds_rejected(self):
        rows = [dict(row, activity="99") for row in self.rows]
        with self.assertRaises(ValueError):
            assess_linked_feasibility(self.inputs(), rows, **self.options)
        with self.assertRaises(ValueError):
            assess_linked_feasibility(self.inputs(), self.rows,
                                      **dict(self.options, minimum_per_group=True))
