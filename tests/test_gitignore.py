"""Regression checks for repository ignore rules using synthetic path names."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
IGNORED = (
    "data/raw/participant.csv", "data/raw/archive.zip", "data/scores.json",
    "data/derived/features.parquet", "private/notes.txt", ".venv/pyvenv.cfg",
    "env/bin/python", ".env", ".env.local", "src/.env.production",
    "credentials.json", "configs/secrets.json", "private.key", "cert.pem",
    "cert.p12", "cert.pfx", "results/generated/report.html",
    "benchmarks/output/metrics.json", "experiments/runs/run.json",
    "mlruns/experiment/meta.yaml", "results/activity.csv", "results/activity.tsv",
    "results/activity.xlsx", "results/activity.parquet", "results/activity.feather",
    "cache/activity.duckdb", "cache/activity.duckdb.wal", "models/model.pkl",
    "models/model.joblib", ".vscode/settings.json",
)
ALLOWED = (
    "README.md", "AGENTS.md", "docs/NEXT_TASK.md", "data/README.md",
    "data/.gitkeep", ".env.example", ".python-version", "pyproject.toml",
    "uv.lock", "src/pipeline.py", "tests/test_gitignore.py",
)


class GitIgnoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        subprocess.run(["git", "init", "-q", "--template="], cwd=self.root,
                       env=self.env, check=True, capture_output=True)
        shutil.copyfile(ROOT / ".gitignore", self.root / ".gitignore")

    def check_paths(self, paths, expected):
        for path in paths:
            with self.subTest(path=path):
                result = subprocess.run(
                    ["git", "-c", f"core.excludesFile={os.devnull}",
                     "check-ignore", "--no-index", "--quiet", "--", path],
                    cwd=self.root, env=self.env, capture_output=True,
                )
                self.assertEqual(result.returncode, expected, result.stderr.decode(errors="replace"))

    def test_sensitive_and_generated_paths_ignored(self):
        self.check_paths(IGNORED, 0)

    def test_source_and_documentation_paths_allowed(self):
        self.check_paths(ALLOWED, 1)


if __name__ == "__main__":
    unittest.main()
