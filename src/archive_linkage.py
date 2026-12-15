"""Strict candidate ZIP linkage for fabricated archive fixtures."""
from dataclasses import dataclass
import re
from zipfile import ZipFile, ZipInfo

from src.archive_inventory import (
    ArchiveError, MAX_MEMBERS, MAX_EXPANDED_BYTES, _parts,
)

IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")


@dataclass(frozen=True)
class ArchiveLinkage:
    """Private member references; not a publishable result."""
    metadata: ZipInfo
    recordings: tuple[tuple[str, str, ZipInfo], ...]


def link_archive(archive: ZipFile, *, root: str) -> ArchiveLinkage:
    """Check one explicit layout, without extracting or opening any members.

    This is a central-directory check, not CRC or byte-budget verification.
    Callers must also perform bounded archive preflight before consuming data.
    """
    if not isinstance(root, str) or (root and not IDENTIFIER.fullmatch(root)):
        raise ArchiveError("Invalid explicit archive root")
    prefix = (root,) if root else ()
    members = archive.infolist()
    if not members or len(members) > MAX_MEMBERS:
        raise ArchiveError("Invalid member count")
    if sum(info.file_size for info in members) > MAX_EXPANDED_BYTES:
        raise ArchiveError("Archive exceeds expanded size limit")
    seen = set()
    identifiers = set()
    metadata = None
    recordings = []
    groups = set()
    allowed_dirs = {prefix + (g,) for g in ("condition", "control")}
    if prefix:
        allowed_dirs.add(prefix)
    for info in members:
        normalized = _parts(info)
        if normalized in seen:
            raise ArchiveError("Duplicate or case-colliding member")
        seen.add(normalized)
        parts = tuple(info.filename.rstrip("/").split("/"))
        if info.is_dir():
            if parts not in allowed_dirs or info.file_size:
                raise ArchiveError("Unexpected directory")
            continue
        if parts == prefix + ("scores.csv",):
            metadata = info
            continue
        if (len(parts) != len(prefix) + 2
                or parts[:len(prefix)] != prefix
                or parts[-2] not in ("condition", "control")
                or not parts[-1].endswith(".csv")):
            raise ArchiveError("Unexpected archive member")
        identifier = parts[-1][:-4]
        if not IDENTIFIER.fullmatch(identifier):
            raise ArchiveError("Invalid recording identifier")
        if identifier.lower() in identifiers:
            raise ArchiveError("Duplicate or conflicting recording identifier")
        identifiers.add(identifier.lower())
        group = parts[-2]
        groups.add(group)
        recordings.append((identifier, group, info))
    if metadata is None or groups != {"condition", "control"}:
        raise ArchiveError("Missing metadata or cohort recordings")
    return ArchiveLinkage(metadata, tuple(sorted(recordings, key=lambda x: x[0])))
