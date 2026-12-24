"""Conservative tracked-path policy, not a content or history security scan."""
import subprocess
from pathlib import PurePosixPath

ROOT_FILES = frozenset({".gitattributes", ".gitignore", ".python-version",
                        "CITATION.cff", "Dockerfile", ".dockerignore",
                        ".streamlit/config.toml", "LICENSE", "README.md",
                        "pyproject.toml", "uv.lock"})
DOC_SUFFIXES = frozenset({".md", ".json", ".svg", ".png"})
WORKFLOWS = frozenset({".github/workflows/repository-checks.yml",
                       ".github/workflows/locked-restore.yml",
                       ".github/workflows/dashboard-checks.yml"})


def allowed_path(path):
    if not isinstance(path, str) or not path or "\\" in path:
        return False
    parts = path.split("/")
    if any(p in ("", ".", "..") for p in parts):
        return False
    if path in ROOT_FILES or path in WORKFLOWS or path == "data/README.md":
        return True
    if len(parts) < 2 or any(p.startswith(".") for p in parts):
        return False
    if any(p.lower() in {"private", "raw", "derived", "generated", "output",
                         "credentials", "secrets", "runs"} for p in parts):
        return False
    suffix = PurePosixPath(path).suffix
    if parts[0] in {"src", "tests", "examples", "benchmarks"}:
        return suffix == ".py"
    if parts[0] == "docs":
        return suffix in DOC_SUFFIXES
    return False


def audit_index(raw):
    """Parse NUL-delimited git ls-files --stage output; return counts only."""
    total = rejected = 0
    for entry in raw.split(b"\0"):
        if not entry:
            continue
        total += 1
        try:
            header, path = entry.split(b"\t", 1)
            mode, _, stage = header.split()
            valid = (mode in (b"100644", b"100755") and stage == b"0"
                     and allowed_path(path.decode("utf-8")))
        except (ValueError, UnicodeError):
            valid = False
        rejected += not valid
    return {"tracked_entries": total, "rejected_entries": rejected}


def main():
    raw = subprocess.check_output(["git", "ls-files", "--stage", "-z"])
    result = audit_index(raw)
    print("Tracked entries:", result["tracked_entries"])
    print("Rejected entries:", result["rejected_entries"])
    if not result["tracked_entries"] or result["rejected_entries"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
