"""The published dashboard numbers must match a fresh run."""
import importlib.util
import json
import unittest
from pathlib import Path

HAS_DASHBOARD = all(importlib.util.find_spec(name) for name in ("matplotlib", "plotly", "sklearn"))
DOCS = Path(__file__).resolve().parents[1] / "docs"


@unittest.skipUnless(HAS_DASHBOARD, "requires the locked dashboard dependency group")
class DashboardEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from examples.generate_dashboard_figures import evidence
        from src.dashboard_ml import evaluate
        from src.dashboard_ml_panel import uncertainty_rows
        labels, results = evaluate()
        cls.fresh = json.loads(json.dumps(evidence(labels, results, uncertainty_rows(labels, results))))
        cls.published = json.loads((DOCS / "verified-dashboard-benchmark.json").read_text(encoding="utf-8"))

    def compare(self, a, b, path="root"):
        if isinstance(a, dict):
            self.assertEqual(a.keys(), b.keys(), path)
            for key in a:
                self.compare(a[key], b[key], f"{path}.{key}")
        elif isinstance(a, list):
            self.assertEqual(len(a), len(b), path)
            for index, pair in enumerate(zip(a, b)):
                self.compare(*pair, f"{path}[{index}]")
        elif isinstance(a, float):
            self.assertAlmostEqual(a, b, places=6, msg=path)
        else:
            self.assertEqual(a, b, path)

    def test_published_numbers_reproduce(self):
        self.compare(self.published, self.fresh)

    def test_model_card_matches_evidence(self):
        card = (DOCS / "dashboard-model-card.md").read_text(encoding="utf-8")
        for row in self.published["ml_benchmark"]["metrics"]:
            cell = f"{row['estimate']:.3f} [{row['lower']:.3f}, {row['upper']:.3f}]"
            line = next(l for l in card.splitlines() if l.startswith(f"| {row['model']} "))
            self.assertIn(cell, line)


if __name__ == "__main__":
    unittest.main()
