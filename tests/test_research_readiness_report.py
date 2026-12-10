import re
import unittest
from pathlib import Path


DOCS = Path(__file__).resolve().parents[1] / "docs"


class ResearchReadinessReportTests(unittest.TestCase):
    def test_report_links_and_scope(self):
        report = (DOCS / "research-readiness-report.md").read_text(encoding="utf-8")
        for target in re.findall(r"\]\(([^)]+)\)", report):
            if not target.startswith("https://"):
                self.assertTrue((DOCS / target.split("#", 1)[0]).is_file(), target)
        self.assertIn("All eight gates", report)
        self.assertIn("remain pending", report)
        self.assertIn("not a manuscript", report)
        self.assertIn("237 tests passed per OS", report)
