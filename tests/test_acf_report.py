import unittest
from pathlib import Path
import xml.etree.ElementTree as ET
from examples.generate_acf_report import demo, render


class ACFReportTests(unittest.TestCase):
    def test_fixture_daily_lag(self):
        for values in demo().values():
            self.assertAlmostEqual(values[24], 2/3)
            self.assertAlmostEqual(values[48], 1/3)
        self.assertAlmostEqual(demo()["Alternating hours"][1], -71/72)

    def test_committed_figure(self):
        path = Path(__file__).resolve().parents[1] / "docs/assets/synthetic-autocorrelation.svg"
        svg = render()
        self.assertEqual(path.read_text(encoding="utf-8"), svg)
        self.assertEqual(ET.fromstring(svg).tag, "{http://www.w3.org/2000/svg}svg")
