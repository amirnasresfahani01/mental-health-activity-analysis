from pathlib import Path
import unittest


class EngineeringReportTests(unittest.TestCase):
    def test_report_navigation_and_scope(self):
        report = Path("docs/final-engineering-report.md").read_text(encoding="utf-8")
        for path in ("README.md", "docs/research-evidence-index.md",
                     "docs/engineering-release-candidate.md"):
            self.assertIn("final-engineering-report.md", Path(path).read_text(encoding="utf-8"))
        for phrase in ("316 passed", "48902114376", "No new human-data analysis",
                       "remain unresolved", "remain\n  pending"):
            self.assertIn(phrase, report)
