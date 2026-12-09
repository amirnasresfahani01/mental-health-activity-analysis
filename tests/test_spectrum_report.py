import importlib.util
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET
from examples.generate_spectrum_report import demo, render


@unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy environment")
class SpectrumReportTests(unittest.TestCase):
    def test_fixture_metrics(self):
        results = demo()
        self.assertEqual(results["Daily sinusoid"].dominant_period_hours, 24)
        self.assertEqual(results["Alternating hours"].dominant_period_hours, 2)
        self.assertAlmostEqual(results["Mixed signal"].daily_bin_power_fraction, 8/9, delta=.002)

    def test_committed_figure(self):
        path = Path(__file__).resolve().parents[1] / "docs/assets/synthetic-spectrum.svg"
        svg = render()
        self.assertEqual(path.read_text(encoding="utf-8"), svg)
        self.assertEqual(ET.fromstring(svg).tag, "{http://www.w3.org/2000/svg}svg")
