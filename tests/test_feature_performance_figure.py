import unittest
from pathlib import Path
import xml.etree.ElementTree as ET
from examples.generate_feature_performance import render


class FeaturePerformanceFigureTests(unittest.TestCase):
    def test_exact_snapshot(self):
        path = Path(__file__).resolve().parents[1] / "docs/assets/verified-feature-performance.svg"
        svg = render()
        self.assertEqual(path.read_text(encoding="utf-8"), svg)
        self.assertEqual(ET.fromstring(svg).tag, "{http://www.w3.org/2000/svg}svg")
