"""Strict input boundary for a candidate local feasibility adapter.

No file, network, logging or outcome access. Results remain private.
"""
import csv
from collections.abc import Mapping
from datetime import datetime
from typing import TextIO

from src.activity_csv import TIMESTAMP
from src.metadata_audit import FieldPolicy, audit_metadata


def iter_timestamps(stream: TextIO):
    """Read a timestamp-only CSV projection, not a raw activity recording."""
    reader = csv.reader(stream, strict=True)
    previous = None
    try:
        if next(reader, None) != ["timestamp", "date"]:
            raise ValueError("Expected timestamp-only projection")
        for row in reader:
            if len(row) != 2 or not TIMESTAMP.fullmatch(row[0]):
                raise ValueError("Invalid timestamp projection row")
            try:
                current = datetime.fromisoformat(row[0])
            except ValueError:
                raise ValueError("Invalid calendar timestamp") from None
            if current.second or row[1] != current.date().isoformat():
                raise ValueError("Invalid minute alignment or date")
            if previous is not None and current <= previous:
                raise ValueError("Duplicate or unordered timestamp")
            previous = current
            yield current
    except (csv.Error, UnicodeError):
        raise ValueError("Malformed timestamp projection") from None
    if previous is None:
        raise ValueError("Empty timestamp projection")


def validate_metadata_input(rows, *, membership: Mapping, policies: Mapping):
    """Reject extra columns and ambiguous whitespace before existing audit."""
    if not policies or any(not isinstance(p, FieldPolicy) for p in policies.values()):
        raise ValueError("Explicit field policies required")
    expected = {"number", *policies}
    validated = []
    for row in rows:
        if not isinstance(row, Mapping) or set(row) != expected:
            raise ValueError("Unexpected metadata schema")
        if any(not isinstance(v, str) or v != v.strip() for v in row.values()):
            raise ValueError("Noncanonical metadata input")
        validated.append(dict(row))
    return audit_metadata(validated, membership=membership, policies=policies)
