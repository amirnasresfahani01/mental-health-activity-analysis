import unittest

from src.repository_guard import allowed_path, audit_index


class RepositoryGuardTests(unittest.TestCase):
    def test_allowed_paths(self):
        for path in ("README.md", "uv.lock", "data/README.md", "src/example.py",
                     "docs/assets/chart.svg", "docs/evidence.json",
                     ".github/workflows/locked-restore.yml", "Dockerfile", ".dockerignore",
                     ".streamlit/config.toml", ".github/workflows/dashboard-checks.yml"):
            self.assertTrue(allowed_path(path), path)

    def test_rejected_paths(self):
        for path in ("data/record.json", "docs/private/report.json", "src/a.csv",
                     "docs/raw/a.png", "results/report.json", "docs/../a.md",
                     "docs/.secret.md", "benchmarks/output/a.py", "/docs/a.md",
                     "docs\\a.md", "archive.zip", "docs/a.xlsx", ".streamlit/secrets.toml",
                     "src/Dockerfile", ".github/workflows/other.yml"):
            self.assertFalse(allowed_path(path), path)

    def test_index_modes_and_stage(self):
        raw = (b"100644 abc 0\tREADME.md\0"
               b"120000 abc 0\tsrc/link.py\0"
               b"160000 abc 0\tsrc/module.py\0"
               b"100644 abc 2\tsrc/conflict.py\0"
               b"100644 abc 0\tdata/raw.json\0")
        self.assertEqual(audit_index(raw), {"tracked_entries": 5, "rejected_entries": 4})

    def test_malformed_and_non_utf8(self):
        self.assertEqual(audit_index(b"bad\0" + b"100644 abc 0\tdocs/\xff.md\0"),
                         {"tracked_entries": 2, "rejected_entries": 2})
