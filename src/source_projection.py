"""Candidate source projection for fabricated CSV fixtures only."""
import csv
from io import StringIO
from typing import TextIO

from src.activity_csv import HEADER
from src.feasibility_input import iter_timestamps


def project_timestamps(source: TextIO) -> StringIO:
    """Return a validated in-memory projection, ignoring activity cell values.

    CSV structure is checked, but activity values are not interpreted or
    validated. No partial projection is returned after any error.
    """
    reader = csv.reader(source, strict=True)
    projection = StringIO(newline="")
    writer = csv.writer(projection, lineterminator="\n")
    writer.writerow(("timestamp", "date"))
    try:
        if next(reader, None) != list(HEADER):
            raise ValueError("Unexpected source header")
        for row in reader:
            if len(row) != 3:
                raise ValueError("Invalid source row width")
            writer.writerow(row[:2])
    except (csv.Error, UnicodeError):
        raise ValueError("Malformed source CSV") from None
    projection.seek(0)
    for _ in iter_timestamps(projection):
        pass
    projection.seek(0)
    return projection
