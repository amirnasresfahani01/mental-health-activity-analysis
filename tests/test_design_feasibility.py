import unittest

from src.design_feasibility import assess_design
from src.metadata_audit import FieldPolicy


class DesignFeasibilityTests(unittest.TestCase):
    def assess(self, condition, control, **kwargs):
        rows, membership = [], {}
        for group, values in (("condition", condition), ("control", control)):
            for i, (age, gender) in enumerate(values):
                key = f"synthetic-{group}-{i}"
                rows.append(dict(number=key, age=age, gender=gender, activity="ignored"))
                membership[key] = group
        return assess_design(
            rows, membership=membership,
            policies={f: FieldPolicy(frozenset({"A", "B"}), frozenset({""}))
                      for f in ("age", "gender")},
            references={"age": "A", "gender": "A"},
            minimum_per_group=kwargs.get("minimum_per_group", 1),
            minimum_residual_df=1,
        )

    def test_full_overlap_and_full_rank(self):
        cells = [("A", "A"), ("A", "B"), ("B", "A"), ("B", "B")]
        r = self.assess(cells, cells)
        self.assertTrue(r["passes_screening"])
        self.assertEqual((r["design_rank"], r["residual_df"]), (4, 4))
        self.assertEqual(r["jointly_supported_cases"], {"condition": 4, "control": 4})

    def test_marginal_overlap_does_not_imply_joint_overlap(self):
        r = self.assess([("A", "A"), ("B", "B")], [("A", "B"), ("B", "A")])
        self.assertIn("no_joint_overlap", r["reasons"])

    def test_partial_overlap(self):
        r = self.assess([("A", "A"), ("A", "B")], [("A", "A"), ("B", "B")])
        self.assertIn("incomplete_joint_overlap", r["reasons"])

    def test_rank_deficiency(self):
        r = self.assess([("A", "A"), ("B", "B")], [("A", "A"), ("B", "B")])
        self.assertIn("rank_deficient_design", r["reasons"])

    def test_missing_values_and_private_output(self):
        r = self.assess([("A", "A"), ("", "B")], [("A", "A")])
        self.assertEqual(r["excluded_cases"], {"condition": 1, "control": 0})
        self.assertNotIn("synthetic-", str(r))
        self.assertNotIn("ignored", str(r))

    def test_thresholds(self):
        r = self.assess([("A", "A")], [("A", "A")], minimum_per_group=3)
        self.assertIn("insufficient_complete_cases", r["reasons"])
        self.assertIn("insufficient_residual_df", r["reasons"])
