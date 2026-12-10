import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ResearchNavigationTests(unittest.TestCase):
    def test_local_evidence_links(self):
        for path in (ROOT / "README.md", ROOT / "docs/research-evidence-index.md"):
            for target in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if target.startswith(("https://", "http://", "#")):
                    continue
                relative = target.split("#", 1)[0]
                self.assertTrue((path.parent / relative).is_file(), target)
