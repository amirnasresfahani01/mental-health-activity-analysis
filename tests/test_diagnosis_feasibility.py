import unittest

from src.diagnosis_feasibility import assess_diagnosis_contrast
from src.metadata_audit import FieldPolicy


class DiagnosisFeasibilityTests(unittest.TestCase):
    def setUp(self):
        # Invented codes, not a Depresjon codebook.
        self.members = {f"fake-{i}": "condition" for i in range(8)}
        self.members["fake-control"] = "control"
        self.rows = [
            {"number": f"fake-{i}", "afftype": value}
            for i, value in enumerate(("X", "X", "Y", "Y", "Z", "", "N", "X"))
        ] + [{"number": "fake-control", "afftype": "P"}]
        self.options = dict(
            membership=self.members,
            eligible_condition_ids=frozenset(f"fake-{i}" for i in range(6)),
            policy=FieldPolicy(frozenset({"X", "Y", "Z"}), frozenset({""}),
                               frozenset({"N"})),
            control_placeholders=frozenset({"P"}),
            target_codes=("X", "Y"),
            minimum_per_target=2,
        )

    def assess(self, rows=None, **changes):
        return assess_diagnosis_contrast(
            self.rows if rows is None else rows, **(self.options | changes)
        )

    def test_accounting_and_private_boundary(self):
        r = self.assess()
        self.assertEqual((r["condition_received"], r["condition_eligible"],
                          r["condition_ineligible"]), (8, 6, 2))
        self.assertEqual([r[f"eligible_{key}"] for key in
                          ("target_a", "target_b", "other", "missing", "not_applicable")],
                         [2, 2, 1, 1, 0])
        self.assertTrue(r["passes_screening"])
        self.assertFalse(r["publication_authorized"])
        self.assertNotIn("fake-", str(r))
        self.assertNotIn("'X'", str(r))

    def test_insufficient_support_not_automatic_pooling(self):
        r = self.assess(minimum_per_target=3)
        self.assertFalse(r["passes_screening"])
        self.assertEqual(r["reasons"], ["insufficient_target_support"])

    def test_no_eligible_cases(self):
        r = self.assess(eligible_condition_ids=frozenset())
        self.assertEqual(r["condition_eligible"], 0)
        self.assertFalse(r["passes_screening"])

    def test_inapplicable_eligible_condition_blocks(self):
        r = self.assess(eligible_condition_ids=frozenset(f"fake-{i}" for i in range(8)))
        self.assertEqual(r["eligible_not_applicable"], 1)
        self.assertIn("eligible_condition_not_applicable", r["reasons"])

    def test_control_cannot_be_a_diagnosis(self):
        rows = self.rows[:-1] + [{"number": "fake-control", "afftype": "X"}]
        with self.assertRaisesRegex(ValueError, "control"):
            self.assess(rows)
        with self.assertRaises(ValueError):
            self.assess(control_placeholders=frozenset({"X"}))

    def test_unrecognized_even_if_ineligible(self):
        rows = [dict(row) for row in self.rows]
        rows[7]["afftype"] = "unexpected"
        with self.assertRaisesRegex(ValueError, "Unrecognized"):
            self.assess(rows)

    def test_linkage_rejects_duplicate_missing_and_unknown(self):
        for rows in (self.rows[:-1], self.rows + self.rows[:1],
                     self.rows + [{"number": "unknown", "afftype": "X"}]):
            with self.subTest(length=len(rows)), self.assertRaises(ValueError):
                self.assess(rows)

    def test_eligibility_rejects_control_unknown_and_mutable(self):
        for ids in (frozenset({"fake-control"}), frozenset({"unknown"}), {"fake-0"}):
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                self.assess(eligible_condition_ids=ids)

    def test_invalid_contrast_and_threshold(self):
        for changes in ({"target_codes": ("X", "X")}, {"target_codes": ("X", "P")},
                        {"target_codes": ["X", "Y"]}, {"minimum_per_target": True},
                        {"minimum_per_target": 1}, {"minimum_per_target": 2.0}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.assess(**changes)

    def test_outcome_blind_access_and_order_invariance(self):
        class GuardedRow(dict):
            def get(self, key, default=None):
                if key not in ("number", "afftype"):
                    raise AssertionError("Unexpected field access")
                return super().get(key, default)
        rows = [GuardedRow(row, activity=object(), madrs1=object())
                for row in reversed(self.rows)]
        self.assertEqual(self.assess(iter(rows)), self.assess())

    def test_invalid_field_type_and_policy(self):
        rows = [dict(row) for row in self.rows]
        rows[0]["afftype"] = None
        with self.assertRaises(ValueError):
            self.assess(rows)
        with self.assertRaises(ValueError):
            self.assess(policy={"X", "Y"})
