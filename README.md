# CleanCSV

A small Python tool that tidies up messy spreadsheet exports. It has no dependencies outside the standard library.

**Status:** new student project, version 0.1.0. It has no established user base yet.

## What it does

- Reads UTF-8 and Windows-encoded files, and writes UTF-8
- Detects comma, semicolon, tab and pipe delimiters, and writes commas
- Removes blank rows, duplicate rows and extra spaces
- Converts the date columns you name to `YYYY-MM-DD`
- Reports every date it couldn't recognise and leaves it unchanged

## Install

From the project folder:

```bash
pip install .
```

## Use

```bash
cleancsv examples/messy.csv clean.csv --date joined
```

Dates such as `03/04/2026` are read as 3 April. Add `--month-first` to read them as 4 March. Add `--keep-duplicates` to keep repeated rows.

From Python:

```python
from pathlib import Path
from cleancsv import clean_bytes

text, report = clean_bytes(Path("examples/messy.csv").read_bytes(), date_columns=["joined"])
print(report.duplicates_removed)
```

## Limitations

- The whole file is loaded into memory.
- Every row must have the same number of cells as the header.
- Encoding and delimiter detection are best guesses, so check the printed summary.

## Test

```bash
pip install -e ".[dev]"
pytest
```

## Case study

[`case-study/`](case-study/) contains a data analysis exercise. **Its figures are invented** and don't describe this repository's real usage.

## License

MIT
