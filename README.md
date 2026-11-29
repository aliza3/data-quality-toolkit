# Data Quality Toolkit

A Python application for profiling CSV datasets and surfacing data-quality issues through a Streamlit dashboard. This portfolio project demonstrates data analysis, configurable validation, explainable rules, modular code, and automated tests.

## Features

- Upload a CSV or use the included synthetic sample
- Preview records and summarize row/column counts
- Profile each column: data type, distinct values, missing/blank count and percentage
- Detect duplicate rows and column names, missing/whitespace-only values, empty columns, and constant columns
- Configure required columns and validate required values
- Apply a simple configurable email-format check to selected columns
- Display a transparent quality score with completeness, uniqueness, and structural-health components
- Download findings and dataset summaries as CSV

## Configurable checks

Use the sidebar to select fields that must exist and contain a value, and select fields that should contain email-like values. The email validation is syntactic only; it does not confirm that an address exists or can receive mail. If a selected field is missing or has duplicate column names, the toolkit reports the issue rather than silently applying a potentially ambiguous rule.

Custom rule findings are currently separate from the quality score. This keeps the score's definition stable and avoids pretending that all rule violations have a universal weighting.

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

Checks are deliberately simple and transparent. The tool does not infer business rules, prove that data is factually correct, automatically repair records, or treat every flagged issue as an error. Review findings in context before changing data. The email rule checks format only and may not capture every valid email address or every invalid one.

## Roadmap

- Numeric ranges, allowed-value lists, and date validation
- Exportable report with charts
- Better CSV encoding and parsing-error handling
- UI polish and accessibility
- More edge-case and integration tests
