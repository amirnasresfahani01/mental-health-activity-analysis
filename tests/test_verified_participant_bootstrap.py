import json
import unittest
from xml.etree import ElementTree
from examples.plot_participant_bootstrap import DOCS, render


class VerifiedBootstrapTests(unittest.TestCase):
    def test_snapshot_and_svg(self):
        data = json.loads((DOCS / "verified-participant-bootstrap.json").read_text(encoding="utf-8"))
        for os in ("windows", "ubuntu"):
            result = data[os]
            self.assertEqual(result["participant_count"], 80)
            self.assertEqual(result["repeats"], 2000)
            self.assertEqual(result["bootstrap_seed"], 2028)
            self.assertEqual(result["split_seed"], 42)
            self.assertEqual(result["folds"], 5)
            self.assertEqual([r["metric"] for r in result["intervals"]],
                             ["roc_auc", "average_precision", "brier_score"])
            for row in result["intervals"]:
                self.assertTrue(0 <= row["lower"] <= row["upper"] <= 1)
        for a, b in zip(data["windows"]["intervals"], data["ubuntu"]["intervals"], strict=True):
            for key in ("estimate", "lower", "upper"):
                self.assertAlmostEqual(a[key], b[key], places=12)
        self.assertAlmostEqual(data["ubuntu"]["intervals"][0]["estimate"], .613125)
        svg = render(data)
        ElementTree.fromstring(svg)
        self.assertEqual(svg.encode("utf-8"), (DOCS / "assets/verified-participant-bootstrap.svg").read_bytes())
