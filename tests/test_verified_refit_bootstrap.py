import json
import unittest
from pathlib import Path


DOCS = Path(__file__).resolve().parents[1] / "docs"


class VerifiedRefitTests(unittest.TestCase):
    def test_snapshot_and_baseline_parity(self):
        data = json.loads((DOCS / "verified-refit-bootstrap.json").read_text(encoding="utf-8"))
        self.assertEqual(data["windows"], data["ubuntu"])
        result = data["ubuntu"]
        for key, value in (("participant_count", 80), ("attempted", 200),
                           ("completed", 200), ("insufficient_unique", 0),
                           ("folds", 5), ("split_seed", 42), ("bootstrap_seed", 2031)):
            self.assertEqual(result[key], value)
        conditional = json.loads((DOCS / "verified-participant-bootstrap.json").read_text(encoding="utf-8"))["ubuntu"]
        self.assertEqual([x["metric"] for x in result["intervals"]],
                         ["roc_auc", "average_precision", "brier_score"])
        for a, b in zip(result["intervals"], conditional["intervals"], strict=True):
            self.assertEqual(a["metric"], b["metric"])
            self.assertAlmostEqual(a["estimate"], b["estimate"], places=12)
            self.assertTrue(0 <= a["lower"] <= a["upper"] <= 1)

    def test_report_links_exist(self):
        import re
        for name in ("verified-refit-bootstrap.md", "comprehensive-synthetic-ml-report.md"):
            report = (DOCS / name).read_text(encoding="utf-8")
            for target in re.findall(r"\]\(([^)]+)\)", report):
                if not target.startswith("https://"):
                    self.assertTrue((DOCS / target).is_file(), target)
