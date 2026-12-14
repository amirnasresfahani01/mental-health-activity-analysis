import unittest

from examples.synthetic_linked_feasibility import run_demo, run_scenario


class SyntheticLinkedFeasibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = run_demo()
        cls.results = cls.report["scenarios"]

    def test_balanced_reference(self):
        r = self.results["balanced"]
        self.assertTrue(r["passes_screening"])
        self.assertEqual(r["design"]["complete_cases"], {"condition": 8, "control": 8})
        self.assertEqual(r["design"]["design_rank"], 4)
        self.assertEqual(r["design"]["residual_df"], 12)
        self.assertEqual(r["design"]["shared_strata_count"], 4)

    def test_missing_and_no_overlap(self):
        self.assertIn("insufficient_complete_cases", self.results["missing_metadata"]["reasons"])
        self.assertIn("no_joint_overlap", self.results["no_overlap"]["reasons"])

    def test_sparse_and_rank_deficient(self):
        r = self.results["sparse"]
        self.assertEqual(r["reasons"], ["sparse_shared_strata"])
        self.assertEqual(r["design"]["sparse_shared_strata_count"], 4)
        self.assertIn("rank_deficient_design", self.results["rank_deficient"]["reasons"])

    def test_window_not_primary_eligibility(self):
        r = self.results["calendar_gap"]
        self.assertTrue(r["passes_screening"])
        self.assertEqual(r["design"], self.results["balanced"]["design"])
        for group in ("condition", "control"):
            self.assertEqual(r["coverage"][group]["primary_eligible"], 8)
            self.assertEqual(r["coverage"][group]["window_eligible"], 0)

    def test_missing_cohort_and_privacy(self):
        self.assertIsNone(self.results["missing_cohort"]["design"])
        self.assertEqual(self.results["missing_cohort"]["reasons"], ["missing_eligible_cohort"])
        self.assertNotIn("invented-", repr(self.report))
        for r in self.results.values():
            self.assertFalse(r["publication_authorized"])

    def test_order_independence(self):
        self.assertEqual(run_scenario("balanced", reverse=True), self.results["balanced"])
