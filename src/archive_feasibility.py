"""Candidate archive-to-feasibility chain; validated on invented fixtures only."""
import hashlib
from io import BytesIO, TextIOWrapper
import re
from zipfile import ZipFile, BadZipFile
import zlib

from src.archive_inventory import ArchiveError, MAX_ARCHIVE_BYTES, MAX_EXPANDED_BYTES, CHUNK
from src.archive_linkage import link_archive
from src.metadata_projection import project_metadata
from src.source_projection import project_timestamps
from src.linked_feasibility import assess_linked_feasibility


def assess_archive(data: bytes, *, expected_sha256: str, root: str,
                   expected_header: tuple[str, ...], policies, references,
                   window_days: int, minimum_per_group: int,
                   minimum_residual_df: int, minimum_per_shared_stratum: int):
    """Use one immutable byte snapshot for integrity, linkage and screening.

    The digest must be supplied independently. No extraction or output writes.
    The digest check is not authorization or proof of publisher provenance.
    All results remain private unless separately reviewed.
    """
    if type(data) is not bytes or not 0 < len(data) <= MAX_ARCHIVE_BYTES:
        raise ArchiveError("Invalid archive byte snapshot")
    if not isinstance(expected_sha256, str) or not re.fullmatch(
            r"[0-9a-fA-F]{64}", expected_sha256):
        raise ArchiveError("Invalid expected SHA-256")
    if hashlib.sha256(data).hexdigest() != expected_sha256.lower():
        raise ArchiveError("SHA-256 mismatch")
    try:
        with ZipFile(BytesIO(data)) as archive:
            linkage = link_archive(archive, root=root)
            total = 0
            # Verify actual byte counts and CRCs before interpreting any CSV.
            for info in archive.infolist():
                if info.is_dir():
                    continue
                count = 0
                with archive.open(info) as member:
                    while block := member.read(CHUNK):
                        count += len(block)
                        total += len(block)
                        if count > info.file_size or total > MAX_EXPANDED_BYTES:
                            raise ArchiveError("Expanded size mismatch or limit")
                if count != info.file_size:
                    raise ArchiveError("Expanded size mismatch")
            membership = {key: group for key, group, _ in linkage.recordings}
            with archive.open(linkage.metadata) as member:
                with TextIOWrapper(member, encoding="utf-8-sig", newline="") as stream:
                    rows = project_metadata(stream, expected_header=expected_header,
                                            membership=membership, policies=policies)

            def recordings():
                for key, _, info in linkage.recordings:
                    with archive.open(info) as member:
                        with TextIOWrapper(member, encoding="utf-8-sig", newline="") as stream:
                            projection = project_timestamps(stream)
                    with projection:
                        yield key, projection

            return assess_linked_feasibility(
                recordings(), rows, membership=membership, policies=policies,
                references=references, window_days=window_days,
                minimum_per_group=minimum_per_group,
                minimum_residual_df=minimum_residual_df,
                minimum_per_shared_stratum=minimum_per_shared_stratum)
    except (OSError, BadZipFile, RuntimeError, NotImplementedError, EOFError, zlib.error):
        raise ArchiveError("Archive could not be read or verified") from None
