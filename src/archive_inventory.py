"""Read-only, bounded ZIP preflight. Run with synthetic data or in approved storage.

No extraction, network access, filenames, participant values or row-level output.
A successful inventory is not evidence of licence, schema or participant validity.
"""
import argparse
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
import re
import stat
import zipfile
import zlib

MAX_ARCHIVE_BYTES = 64 * 1024**2
MAX_EXPANDED_BYTES = 512 * 1024**2
MAX_MEMBERS = 512
CHUNK = 64 * 1024
PORTABLE = re.compile(r"[A-Za-z0-9_.-]+")
RESERVED = {"CON", "PRN", "AUX", "NUL"} | {f"{p}{i}" for p in ("COM", "LPT") for i in range(1,10)}


class ArchiveError(ValueError):
    """Generic preflight failure; messages deliberately omit member names."""


@dataclass(frozen=True)
class Inventory:
    sha256: str
    archive_bytes: int
    expanded_bytes: int
    files: int
    condition_csv: int
    control_csv: int
    scores_csv: int
    other_files: int
    publisher_checksum_matched: bool | None


def _parts(info):
    name = info.orig_filename
    if name != info.filename or "\\" in name or name.startswith("/"):
        raise ArchiveError("Nonportable member path")
    parts = name.rstrip("/").split("/")
    if any(not PORTABLE.fullmatch(p) or p in (".","..") or p.endswith(".")
           or p.split(".")[0].upper() in RESERVED for p in parts):
        raise ArchiveError("Nonportable member path")
    mode = stat.S_IFMT(info.external_attr >> 16)
    if mode not in (0, stat.S_IFREG, stat.S_IFDIR):
        raise ArchiveError("Special member type")
    if mode == stat.S_IFDIR and not info.is_dir() or mode == stat.S_IFREG and info.is_dir():
        raise ArchiveError("Inconsistent member type")
    if info.flag_bits & 1:
        raise ArchiveError("Encrypted member")
    return tuple(p.lower() for p in parts)


def inspect_archive(path: Path, *, expected_sha256: str | None = None) -> Inventory:
    """Check all declared sizes, portable paths and actual CRCs; never extract."""
    if expected_sha256 is not None and not re.fullmatch(r"[a-fA-F0-9]{64}", expected_sha256):
        raise ArchiveError("Invalid expected SHA-256")
    try:
        with path.open("rb") as source:
            digest = hashlib.sha256()
            size = 0
            while block := source.read(CHUNK):
                size += len(block)
                if size > MAX_ARCHIVE_BYTES:
                    raise ArchiveError("Archive exceeds compressed size limit")
                digest.update(block)
            sha = digest.hexdigest()
            if expected_sha256 is not None and sha != expected_sha256.lower():
                raise ArchiveError("SHA-256 mismatch")
            source.seek(0)
            with zipfile.ZipFile(source) as archive:
                members = archive.infolist()
                if not members or len(members) > MAX_MEMBERS:
                    raise ArchiveError("Invalid member count")
                total = sum(i.file_size for i in members)
                if total > MAX_EXPANDED_BYTES:
                    raise ArchiveError("Archive exceeds expanded size limit")
                seen = {}
                files = condition = control = scores = other = actual = 0
                for info in members:
                    parts = _parts(info)
                    if parts in seen:
                        raise ArchiveError("Duplicate or case-colliding member")
                    seen[parts] = info.is_dir()
                    if info.is_dir():
                        if info.file_size:
                            raise ArchiveError("Nonempty directory member")
                        continue
                    files += 1
                    if parts[-1] == "scores.csv":
                        scores += 1
                    elif len(parts) >= 2 and parts[-1].endswith(".csv") and parts[-2] == "condition":
                        condition += 1
                    elif len(parts) >= 2 and parts[-1].endswith(".csv") and parts[-2] == "control":
                        control += 1
                    else:
                        other += 1
                for parts in seen:
                    if any(seen.get(parts[:n]) is False for n in range(1,len(parts))):
                        raise ArchiveError("File-directory path conflict")
                for info in members:
                    if info.is_dir():
                        continue
                    count = 0
                    with archive.open(info) as member:
                        while block := member.read(CHUNK):
                            count += len(block)
                            actual += len(block)
                            if count > info.file_size or actual > MAX_EXPANDED_BYTES:
                                raise ArchiveError("Expanded size mismatch or limit")
                    if count != info.file_size:
                        raise ArchiveError("Expanded size mismatch")
                if not files:
                    raise ArchiveError("Archive contains no files")
                return Inventory(sha,size,actual,files,condition,control,scores,other,
                                 True if expected_sha256 is not None else None)
    except (OSError, zipfile.BadZipFile, RuntimeError, NotImplementedError, EOFError, zlib.error):
        raise ArchiveError("Archive could not be read or verified") from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--expected-sha256")
    args = parser.parse_args()
    try:
        result = inspect_archive(args.archive, expected_sha256=args.expected_sha256)
    except ArchiveError as error:
        parser.exit(2, f"Preflight failed: {error}\n")
    print(json.dumps(asdict(result), indent=2))


if __name__ == "__main__":
    main()
