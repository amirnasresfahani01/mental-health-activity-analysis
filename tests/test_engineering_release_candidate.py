import re
import unittest
from pathlib import Path


class ReleaseCandidateTests(unittest.TestCase):
    def test_links_and_scope(self):
        docs = Path(__file__).resolve().parents[1] / "docs"
        report = (docs / "engineering-release-candidate.md").read_text(encoding="utf-8")
        for target in re.findall(r"\]\(([^)]+)\)", report):
            if not target.startswith("https://"):
                self.assertTrue((docs / target).is_file(), target)
        for text in ("309 tests without skips", "72 skipped", "remain pending",
                     "No version tag or licence change", "does not inspect contents or history"):
            self.assertIn(text, report)
