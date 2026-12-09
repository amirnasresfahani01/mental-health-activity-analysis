import json
import unittest
from xml.etree import ElementTree
from examples.plot_label_permutation import DOCS, render


class VerifiedLabelPermutationTests(unittest.TestCase):
    def test_snapshot_and_svg(self):
        result = json.loads((DOCS / "verified-label-permutation.json").read_text(encoding="utf-8"))
        self.assertEqual(len(result["null_auc"]), 199)
        self.assertEqual(result["observed_auc"], .613125)
        self.assertEqual(sum(v >= result["observed_auc"] for v in result["null_auc"]), 13)
        self.assertEqual(result["exceedances"], 13)
        self.assertEqual(result["p_value"], 14 / 200)
        svg = render(result)
        ElementTree.fromstring(svg)
        self.assertEqual(svg.encode("utf-8"), (DOCS / "assets/verified-label-permutation.svg").read_bytes())
