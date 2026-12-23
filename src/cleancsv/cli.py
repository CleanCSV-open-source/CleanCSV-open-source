"""Command-line interface."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import clean_bytes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="cleancsv", description="Tidy up a messy CSV file."
    )
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--date", action="append", default=[], metavar="COLUMN",
        help="column to convert to YYYY-MM-DD (repeatable)",
    )
    parser.add_argument(
        "--month-first", action="store_true",
        help="read 03/04/2026 as 4 March (default: 3 April)",
    )
    parser.add_argument("--keep-duplicates", action="store_true")
    args = parser.parse_args(argv)

    try:
        if args.input.resolve() == args.output.resolve():
            raise ValueError("output must be a different file from the input")
        text, report = clean_bytes(
            args.input.read_bytes(),
            date_columns=args.date,
            day_first=not args.month_first,
            keep_duplicates=args.keep_duplicates,
        )
        args.output.write_text(text, encoding="utf-8", newline="")
    except (OSError, ValueError) as error:
        print(f"cleancsv: {error}", file=sys.stderr)
        return 1

    print(f"Read as {report.encoding}, delimiter {report.delimiter!r}")
    print(f"Rows: {report.rows_in} in, {report.rows_out} out")
    print(f"Blank rows removed: {report.blank_rows_removed}")
    print(f"Duplicates removed: {report.duplicates_removed}")
    print(f"Dates converted: {report.dates_converted}")
    for item in report.unparsed_dates:
        print(f"Date not recognised, left unchanged: {item}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
