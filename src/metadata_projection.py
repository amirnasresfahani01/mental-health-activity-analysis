"""Candidate metadata projection for fabricated source fixtures."""
import csv
from collections.abc import Mapping
from typing import TextIO

from src.feasibility_input import validate_metadata_input

# Provisional publisher field names, not an observed archive schema.
KNOWN_FIELDS = frozenset({
    "number", "days", "gender", "age", "afftype", "melanch", "inpatient",
    "edu", "marriage", "work", "madrs1", "madrs2",
})


def project_metadata(source: TextIO, *, expected_header: tuple[str, ...],
                     membership: Mapping, policies: Mapping) -> list[dict[str, str]]:
    """Project only identifiers and explicit primary covariates.

    The caller supplies the reviewed exact source header. Discarded clinical
    fields are not interpreted. No normalization or inferred code mapping.
    The returned rows remain private and must never be published.
    """
    if not policies or not set(policies) <= {"age", "gender"}:
        raise ValueError("Only primary covariates supported")
    required = {"number", *policies}
    if (type(expected_header) is not tuple
            or any(not isinstance(f, str) for f in expected_header)
            or len(expected_header) != len(set(expected_header))
            or not required <= set(expected_header) <= KNOWN_FIELDS):
        raise ValueError("Invalid explicit metadata header")
    reader = csv.reader(source, strict=True)
    projected = []
    try:
        if next(reader, None) != list(expected_header):
            raise ValueError("Unexpected metadata source header")
        indices = {field: expected_header.index(field)
                   for field in sorted(required)}
        for row in reader:
            if len(row) != len(expected_header):
                raise ValueError("Invalid metadata source row width")
            projected.append({field: row[i] for field, i in indices.items()})
    except (csv.Error, UnicodeError):
        raise ValueError("Malformed metadata source CSV") from None
    validate_metadata_input(projected, membership=membership, policies=policies)
    return projected
