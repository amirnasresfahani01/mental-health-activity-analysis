"""Strict streaming validation of a provisional single-recording CSV schema."""
import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import re
from collections.abc import Iterator
from typing import TextIO

from src.activity_summary import ActivitySummary, summarize_activity

HEADER = ('timestamp', 'date', 'activity')
TIMESTAMP = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}')
COUNT = re.compile(r'[0-9]+')


class CSVValidationError(ValueError):
    """Invalid recording; no partial summary should be used."""


@dataclass(frozen=True, slots=True)
class RecordingSummary:
    activity: ActivitySummary
    missing_minute_slots: int
    gap_count: int


def iter_observations(stream: TextIO) -> Iterator[tuple[datetime, int]]:
    """Yield validated rows; consumers must exhaust before accepting results.

    This is a provisional contract, not a verified Depresjon file schema.
    No timezone conversion, gap filling, or sorting is performed.
    """
    reader = csv.reader(stream, strict=True)
    previous = None
    try:
        if next(reader, None) != list(HEADER):
            raise CSVValidationError('Expected timestamp,date,activity header')
        for row in reader:
            line = reader.line_num
            if len(row) != 3:
                raise CSVValidationError(f'Line {line}: expected three fields')
            timestamp, date, activity = row
            if not TIMESTAMP.fullmatch(timestamp):
                raise CSVValidationError(f'Line {line}: invalid timestamp format')
            try:
                current = datetime.fromisoformat(timestamp)
            except ValueError:
                raise CSVValidationError(f'Line {line}: invalid calendar timestamp') from None
            if current.second or date != current.date().isoformat():
                raise CSVValidationError(f'Line {line}: minute alignment or date mismatch')
            if previous is not None and current <= previous:
                raise CSVValidationError(f'Line {line}: duplicate or non-increasing timestamp')
            if not COUNT.fullmatch(activity):
                raise CSVValidationError(f'Line {line}: missing or invalid activity')
            try:
                count = int(activity)
            except ValueError:
                raise CSVValidationError(f'Line {line}: integer conversion failed') from None
            previous = current
            yield current, count
    except csv.Error:
        raise CSVValidationError(f'Line {reader.line_num}: malformed CSV') from None
    if previous is None:
        raise CSVValidationError('Recording has no observations')


def summarize_csv(stream: TextIO) -> RecordingSummary:
    """Validate one recording and summarize it in a single pass."""
    gap_count = missing_slots = 0
    previous = None

    def values():
        nonlocal gap_count, missing_slots, previous
        for current, count in iter_observations(stream):
            if previous is not None:
                delta = current - previous
                minutes = delta.days * 1440 + delta.seconds // 60
                if minutes > 1:
                    gap_count += 1
                    missing_slots += minutes - 1
            previous = current
            yield count

    summary = summarize_activity(values())
    return RecordingSummary(summary, missing_slots, gap_count)


def summarize_csv_file(path: Path) -> RecordingSummary:
    """Read a local UTF-8 CSV without storing its observations in memory."""
    try:
        with path.open('r', encoding='utf-8-sig', newline='') as stream:
            return summarize_csv(stream)
    except UnicodeError:
        raise CSVValidationError('Recording must be UTF-8 encoded') from None
