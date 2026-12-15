"""Verify the reviewed fabricated ZIP evidence against the live demo."""
import json
from pathlib import Path
import unittest

from examples.synthetic_archive_feasibility import run_demo


class VerifiedArchiveFeasibilityTests(unittest.TestCase):
    def test_cross_platform_snapshot_matches_demo(self):
        path = Path(__file__).resolve().parents[1] / "docs" / "verified-archive-feasibility.json"
        evidence = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(evidence["windows"], evidence["ubuntu"])
        self.assertEqual(run_demo(), evidence["ubuntu"])

    def test_snapshot_scope_and_window_distinction(self):
        path = Path(__file__).resolve().parents[1] / "docs" / "verified-archive-feasibility.json"
        report = json.loads(path.read_text(encoding="utf-8"))["ubuntu"]
        self.assertEqual(report["classification"], "fabricated_archive_demo")
        for name, count in (("balanced", 8), ("calendar_gap", 0)):
            item = report[name]
            self.assertFalse(item["publication_authorized"])
            self.assertTrue(item["passes_screening"])
            for group in ("condition", "control"):
                self.assertEqual(item["coverage"][group]["window_eligible"], count)
