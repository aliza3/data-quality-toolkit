# Data Quality Toolkit

A Python application for profiling CSV datasets and surfacing data-quality issues through a Streamlit dashboard. This portfolio project demonstrates data analysis, configurable validation, explainable rules, modular code, and automated tests.

## Features

- Upload a CSV or use the included synthetic sample
- Preview records and summarize row/column counts
- Profile each column: data type, distinct values, missing/blank count and percentage
- Detect duplicate rows and column names, missing/whitespace-only values, empty columns, and constant columns
- Configure required columns and validate required values
- Apply a simple configurable email-format check to selected columns
- Set inclusive numeric minimum and/or maximum values for selected columns
- Define allowed-value lists for categorical columns
- Display a transparent quality score with completeness, uniqueness, and structural-health components
- Download findings and dataset summaries as CSV

## Configurable checks

Use the sidebar to choose required fields and email-format checks. Expand **Numeric ranges** to set a minimum, maximum, or both for a column. Expand **Allowed values** to provide a comma-separated list of permitted values. Allowed-value matching is case-sensitive and trims surrounding whitespace.

Blank/null cells are ignored by numeric-range and allowed-value rules; use the required-field rule when those cells must be populated. Numeric rules flag populated values that cannot be interpreted as numbers as well as values outside the configured inclusive bounds. A rule targeting a missing column or duplicate column name is reported rather than silently applied to an ambiguous field.

The email validation is syntactic only; it does not confirm that an address exists or can receive mail. Custom rule findings are separate from the quality score. This keeps the score's definition stable and avoids pretending that all rule violations have a universal weighting.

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

Checks are deliberately simple and transparent. The tool does not infer business rules, prove that data is factually correct, automatically repair records, or treat every flagged issue as an error. Review findings in context before changing data. The email rule checks format only and may not capture every valid email address or every invalid one. Allowed-value rules are case-sensitive and are manually configured; numeric ranges do not attempt to infer units or convert date-like values.

## Roadmap

- Richer profiling: distributions, outliers, and inconsistent types
- UI polish and accessibility
- More edge-case tests and GitHub Actions CI
- Exportable report with charts
- Better CSV encoding and parsing-error handling
- Deployment and README screenshots/demo
