"""Core cleaning functions. Standard library only."""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass, field
from datetime import datetime

DAY_FIRST = ("%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%d/%m/%y")
MONTH_FIRST = ("%m/%d/%Y", "%m-%d-%Y", "%m.%d.%Y", "%m/%d/%y")
UNAMBIGUOUS = ("%Y-%m-%d", "%Y/%m/%d", "%d %B %Y", "%d %b %Y", "%B %d, %Y")


@dataclass
class Report:
    """What was changed, and what could not be."""

    encoding: str = ""
    delimiter: str = ""
    rows_in: int = 0
    rows_out: int = 0
    blank_rows_removed: int = 0
    duplicates_removed: int = 0
    dates_converted: int = 0
    unparsed_dates: list[str] = field(default_factory=list)


def decode(raw: bytes) -> tuple[str, str]:
    """Decode bytes as UTF-8, falling back to Windows-1252 then Latin-1."""
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            return raw.decode(encoding), encoding
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1"), "latin-1"


def detect_delimiter(text: str) -> str:
    """Guess the delimiter, defaulting to a comma."""
    try:
        return csv.Sniffer().sniff(text[:8192], delimiters=",;\t|").delimiter
    except csv.Error:
        return ","


def parse_date(value: str, day_first: bool = True) -> str | None:
    """Return an ISO 8601 date, or None if the value is not recognised."""
    for fmt in UNAMBIGUOUS + (DAY_FIRST if day_first else MONTH_FIRST):
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def clean_bytes(
    raw: bytes,
    date_columns: list[str] | None = None,
    day_first: bool = True,
    keep_duplicates: bool = False,
) -> tuple[str, Report]:
    """Clean raw CSV bytes and return (clean CSV text, report).

    Unrecognised dates are left unchanged and listed in the report.
    Raises ValueError for empty input, a missing date column, or a row
    with more or fewer cells than the header.
    """
    text, encoding = decode(raw)
    if not text.strip():
        raise ValueError("the file is empty")

    report = Report(encoding=encoding, delimiter=detect_delimiter(text))
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=report.delimiter)
    rows = [[" ".join(cell.split()) for cell in row] for row in reader]
    filled = [(n, row) for n, row in enumerate(rows, start=1) if any(row)]
    header = filled[0][1]
    body = filled[1:]

    report.rows_in = len(rows) - 1
    report.blank_rows_removed = len(rows) - len(filled)

    missing = [name for name in date_columns or [] if name not in header]
    if missing:
        raise ValueError(f"date column not found: {', '.join(missing)}")
    date_indexes = [header.index(name) for name in date_columns or []]

    output, seen = [], set()
    for number, row in body:
        if len(row) != len(header):
            raise ValueError(
                f"row {number} has {len(row)} cells, expected {len(header)}"
            )
        for index in date_indexes:
            if not row[index]:
                continue
            parsed = parse_date(row[index], day_first)
            if parsed is None:
                report.unparsed_dates.append(f"row {number}: {row[index]}")
            elif parsed != row[index]:
                row[index] = parsed
                report.dates_converted += 1
        key = tuple(row)
        if key in seen and not keep_duplicates:
            report.duplicates_removed += 1
            continue
        seen.add(key)
        output.append(row)

    report.rows_out = len(output)
    buffer = io.StringIO(newline="")
    csv.writer(buffer, lineterminator="\n").writerows([header, *output])
    return buffer.getvalue(), report
