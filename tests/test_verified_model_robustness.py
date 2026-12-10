import json
import unittest
from xml.etree import ElementTree
from examples.plot_model_robustness import DOCS, render


class VerifiedRobustnessTests(unittest.TestCase):
    def test_snapshot_and_svg(self):
        data = json.loads((DOCS / "verified-model-robustness.json").read_text(encoding="utf-8"))
        for kind, key, field, levels in (
                ("missingness", "missingness_stress", "fraction", [0, .1, .25, .5, 1]),
                ("noise", "feature_noise", "amplitude", [0, .25, .5, 1, 2])):
            a, b = (data[kind][os][key] for os in ("ubuntu", "windows"))
            self.assertEqual([r[field] for r in a], levels)
            self.assertEqual([r["repeats"] for r in a], [1, 20, 20, 20, 20])
            self.assertAlmostEqual(a[0]["roc_auc"], .613125)
            for x, y in zip(a, b, strict=True):
                self.assertEqual(x.keys(), y.keys())
                self.assertEqual(x["eligible_cells"], 148)
                for k in x:
                    self.assertAlmostEqual(x[k], y[k], places=12)
        svg = render(data)
        ElementTree.fromstring(svg)
        self.assertEqual(svg.encode("utf-8"), (DOCS / "assets/verified-model-robustness.svg").read_bytes())
