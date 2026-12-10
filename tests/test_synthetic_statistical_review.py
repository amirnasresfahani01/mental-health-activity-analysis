import unittest
from pathlib import Path
from xml.etree import ElementTree

from examples.synthetic_statistical_review import run_demo, render


class SyntheticStatisticalReviewTests(unittest.TestCase):
    def test_screening_and_blocked_case(self):
        r = run_demo()
        self.assertEqual(r["data_kind"], "synthetic_only")
        self.assertTrue(r["screen"]["passes_screening"])
        self.assertEqual(r["screen"]["condition_eligible"], 6)
        self.assertFalse(r["blocked_screen"]["passes_screening"])
        self.assertEqual(r["blocked_screen"]["reasons"], ["insufficient_target_support"])
        self.assertFalse(r["publication_authorized_for_human_data"])

    def test_fixed_family_and_exact_counts(self):
        features = run_demo()["features"]
        self.assertEqual([r["feature"] for r in features],
                         ["Influential point", "Separated groups", "Constant feature"])
        self.assertEqual([r["exact"]["partitions"] for r in features], [20] * 3)
        self.assertEqual([r["exact"]["exceedances"] for r in features], [20, 2, 20])
        self.assertEqual([r["exact"]["mean_difference"] for r in features], [1, -6, 0])

    def test_sensitivity_and_multiplicity(self):
        features = run_demo()["features"]
        expected = [(-2, 2.5, 1), (-6.5, -5.5, 0), (0, 0, 0)]
        for row, values, adjusted in zip(features, expected, (1, .3, 1), strict=True):
            s = row["sensitivity"]
            self.assertEqual((s["minimum_deleted_difference"],
                              s["maximum_deleted_difference"], s["sign_reversals"]), values)
            self.assertAlmostEqual(row["holm_p"], adjusted)

    def test_output_is_deterministic_and_no_identifiers(self):
        r = run_demo()
        self.assertEqual(r, run_demo())
        self.assertNotIn("fake-", repr(r))

    def test_committed_figure_matches_generator(self):
        path = Path(__file__).resolve().parents[1] / "docs/assets/synthetic-statistical-review.svg"
        svg = render()
        ElementTree.fromstring(svg)
        self.assertEqual(path.read_text(encoding="utf-8"), svg)
