import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from examples.synthetic_linked_feasibility import run_demo

ROOT = Path(__file__).resolve().parents[1]


class VerifiedLinkedFeasibilityTests(unittest.TestCase):
    def test_snapshot_matches_live_fabricated_demo(self):
        snapshot = json.loads((ROOT / "docs/verified-linked-feasibility.json").read_text(encoding="utf-8"))
        self.assertEqual(snapshot["ubuntu"], snapshot["windows"])
        self.assertEqual(run_demo(), snapshot["ubuntu"])
        self.assertEqual(len(snapshot["ubuntu"]["scenarios"]), 7)
        self.assertEqual(snapshot["classification"], "verified_fabricated_feasibility")

    def test_figure_has_all_scenarios(self):
        root = ET.parse(ROOT / "docs/assets/verified-linked-feasibility.svg").getroot()
        text = " ".join(root.itertext())
        for label in ("Balanced", "Calendar gap", "Missing cohort", "Missing metadata",
                      "No overlap", "Rank deficient", "Sparse strata"):
            self.assertIn(label, text)
