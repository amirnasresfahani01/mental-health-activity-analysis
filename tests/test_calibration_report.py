import unittest
from pathlib import Path
import xml.etree.ElementTree as ET
from examples.generate_calibration_report import render


class CalibrationReportTests(unittest.TestCase):
    def test_exact_snapshot(self):
        svg = render()
        path = Path(__file__).resolve().parents[1] / "docs/assets/synthetic-calibration.svg"
        self.assertEqual(path.read_text(encoding="utf-8"), svg)
        root = ET.fromstring(svg)
        self.assertEqual(len(root.findall(".//{http://www.w3.org/2000/svg}circle")), 3)
