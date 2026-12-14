# Data Quality Toolkit

A Python application for profiling CSV datasets and surfacing data-quality issues through a Streamlit dashboard. This portfolio project demonstrates data analysis, configurable validation, explainable rules, modular code, and automated tests.

## Features

- Upload a CSV or use the included synthetic sample
- Preview records and summarize row/column counts
- Profile each column: data type, distinct values, missing/blank count and percentage
- Summarize numeric columns with minimum, quartiles, median, mean, and maximum
- Flag potential numeric outliers using the 1.5 × IQR rule
- Identify columns containing a mixture of numeric and text values
- Detect duplicate rows and column names, missing/whitespace-only values, empty columns, and constant columns
- Configure required columns and validate required values
- Apply a simple configurable email-format check to selected columns
- Set inclusive numeric minimum and/or maximum values for selected columns
- Define allowed-value lists for categorical columns
- Display a transparent quality score with completeness, uniqueness, and structural-health components
- Filter findings interactively by severity and column
- Download findings and dataset summaries as CSV

## Reviewing findings

The dashboard initially displays all detected findings. Use the severity and column filters to narrow the table; a count shows how many findings match. The findings CSV download always contains all findings, regardless of the active dashboard filters.

## Profiling and outlier interpretation

Numeric summaries include values that are already numeric and strings that can be parsed as numbers. For each column with numeric values, the profile reports count, minimum, first quartile (Q1), median, mean, third quartile (Q3), maximum, and outlier count.

Outliers are identified with the conventional 1.5 × IQR fences: values below Q1 − 1.5 × IQR or above Q3 + 1.5 × IQR. This is a screening heuristic, not proof that a value is wrong. Review flagged values in the context of the dataset and its domain.

Columns containing both numeric and non-numeric populated values are labelled as mixed and show the number of values that could not be parsed as numeric. This is a lightweight consistency signal; it does not infer every possible date, identifier, or domain-specific type.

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

- UI polish and accessibility
- More edge-case tests and GitHub Actions CI
- Exportable report with charts
- Better CSV encoding and parsing-error handling
- Deployment and README screenshots/demo
