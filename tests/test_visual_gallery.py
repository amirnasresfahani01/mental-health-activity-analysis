import unittest
from examples.visual_gallery_check import run_demo


class VisualGalleryTests(unittest.TestCase):
    def test_published_fixture_metrics(self):
        results = run_demo()
        for name, m10, l5, ra, iv in (
            ("Repeated daily pattern", 200, 20, 180/220, 0.3476861167002012),
            ("Alternating hourly pattern", 110, 92, 18/202, 4),
        ):
            r = results[name]
            self.assertEqual(len(r["profile"]), 24)
            self.assertEqual(r["amplitude"]["m10"], m10)
            self.assertEqual(r["amplitude"]["l5"], l5)
            self.assertAlmostEqual(r["amplitude"]["relative_amplitude"], ra)
            self.assertAlmostEqual(r["stability"]["interdaily_stability"], 1)
            self.assertAlmostEqual(r["stability"]["intradaily_variability"], iv)

    def test_committed_svg_matches_python_generator(self):
        from pathlib import Path
        from xml.etree import ElementTree
        from examples.generate_visual_reports import render
        path = Path(__file__).resolve().parents[1] / "docs/assets/synthetic-activity-profiles.svg"
        svg = render()
        ElementTree.fromstring(svg)
        self.assertEqual(path.read_text(encoding="utf-8"), svg)
