import unittest
from pathlib import Path
import xml.etree.ElementTree as ET
from examples.generate_ranking_report import render


class RankingReportTests(unittest.TestCase):
    def test_exact_snapshot(self):
        svg = render()
        path = Path(__file__).resolve().parents[1] / "docs/assets/verified-ranking-curves.svg"
        self.assertEqual(path.read_text(encoding="utf-8"), svg)
        root = ET.fromstring(svg)
        self.assertEqual(len(root.findall(".//{http://www.w3.org/2000/svg}polyline")), 2)
