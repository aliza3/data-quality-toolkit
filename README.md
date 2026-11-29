# Data Quality Toolkit

A beginner-friendly Python application that profiles CSV datasets and reports basic quality issues. This portfolio project demonstrates data analysis, transparent rules, a small web UI, and automated tests.

## Features

- Upload a CSV or use the included synthetic sample
- Preview records and summarize row/column counts
- Profile each column: type, distinct values, missing/blank count and percentage
- Detect duplicate rows, duplicate column names, missing/whitespace-only values, empty columns, and constant columns
- Display a transparent quality score with separate completeness, uniqueness, and structural-health components
- Download findings and a dataset summary as CSV

## Quality score

The score is an illustrative heuristic, not an industry standard:

- **Completeness (50%):** percentage of cells that are not null or whitespace-only
- **Uniqueness (30%):** percentage of rows that are not duplicates
- **Structural health (20%):** starts at 100 and deducts 25 points per empty column and duplicate column-name occurrence, capped at 100 points of penalty

Constant columns are reported as low-severity observations but do not reduce the score because they may be valid by design. The score is rounded to a whole number.

## Run locally

Requires Python 3.10 or newer (recommended).

```bash
python -m venv .venv
```

Activate the environment:

- macOS/Linux: `source .venv/bin/activate`
- Windows PowerShell: `.venv\\Scripts\\Activate.ps1`

Install and launch:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Run tests

```bash
pytest
```

## Sample data and privacy

The included sample CSV is synthetic and intentionally includes duplicate records, missing fields, and an invalid-looking email value. Do not upload confidential or personal data to a hosted demo.

## Limitations

Checks are deliberately simple and transparent. The tool does not infer business rules, prove that data is factually correct, automatically repair records, or treat every flagged issue as an error. Review findings in context before changing data.

## Planned improvements

- Configurable validation rules and column-specific expectations
- Stronger type consistency and format checks
- Report export with charts
- Improved handling of unusual CSV encodings and parsing errors
- Accessibility and UI polish
- Expanded tests for malformed input and rule configuration
