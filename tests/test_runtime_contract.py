import re
import tomllib
import unittest
from pathlib import Path


class RuntimeContractTests(unittest.TestCase):
    def test_exact_runtime_pin_agrees(self):
        pin = Path(".python-version").read_text().strip()
        self.assertRegex(pin, r"^3\.12\.\d+$")
        manifest = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))
        lock = tomllib.loads(Path("uv.lock").read_text(encoding="utf-8"))
        self.assertEqual(manifest["project"]["requires-python"], "==" + pin)
        self.assertEqual(lock["requires-python"], "==" + pin)
        workflow = Path(".github/workflows/locked-restore.yml").read_text(encoding="utf-8")
        self.assertIn("uv python install " + pin, workflow)
        self.assertIn("--python " + pin + " --no-python-downloads", workflow)
        self.assertIn("sys.version_info[:3] == (" + pin.replace(".", ",") + ")", workflow)
        for path in ("README.md", "docs/engineering-release-candidate.md"):
            doc = Path(path).read_text(encoding="utf-8")
            self.assertEqual(re.findall(r"uv sync --locked --python (\d+\.\d+\.\d+)", doc), [pin])

    def test_restore_commands_have_separate_steps(self):
        workflow = Path(".github/workflows/locked-restore.yml").read_text(encoding="utf-8")
        for command in ("uv --version", "uv lock --check --no-cache", "uv pip check"):
            self.assertIn("        run: " + command + "\n", workflow)
