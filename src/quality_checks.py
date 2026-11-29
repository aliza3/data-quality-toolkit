import re
import pandas as pd

EMAIL_PATTERN = re.compile(r"^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$")


def _is_blank(value) -> bool:
    return isinstance(value, str) and value.strip() == ""


def _finding(issue, column, count, severity, recommendation):
    return {
        "issue": issue,
        "column": column,
        "count": count,
        "severity": severity,
        "recommendation": recommendation,
    }


def run_quality_checks(
    df: pd.DataFrame,
    required_columns: list[str] | None = None,
    email_columns: list[str] | None = None,
) -> dict:
    """Run built-in and optional configurable checks.

    Score weights: completeness 50%, row uniqueness 30%, and structural health 20%.
    Custom rule findings do not affect the illustrative score.
    """
    findings = []
    rows, columns = df.shape
    required_columns = required_columns or []
    email_columns = email_columns or []

    duplicated_names = df.columns[df.columns.duplicated()].tolist()
    if duplicated_names:
        findings.append(_finding(
            "Duplicate column names", ", ".join(map(str, duplicated_names)),
            len(duplicated_names), "High",
            "Rename duplicate columns so each field is uniquely identified.",
        ))

    duplicate_rows = int(df.duplicated().sum()) if rows else 0
    if duplicate_rows:
        findings.append(_finding(
            "Duplicate rows", "(entire row)", duplicate_rows, "Medium",
            "Review repeated records; remove only if they are unintended.",
        ))

    missing_cells = 0
    empty_columns = 0
    constant_columns = 0
    blank_string_cells = 0

    for position, col in enumerate(df.columns):
        series = df.iloc[:, position]
        missing = int(series.isna().sum())
        blank_strings = int(series.map(_is_blank).sum())
        missing_total = missing + blank_strings
        missing_cells += missing_total
        blank_string_cells += blank_strings
        label = str(col)

        if missing_total:
            findings.append(_finding(
                "Missing or blank values", label, missing_total, "Medium",
                "Review nulls and whitespace-only values; decide whether they are acceptable.",
            ))

        non_missing = series[~series.isna()]
        non_blank = non_missing[~non_missing.map(_is_blank)]
        unique_count = int(non_blank.nunique(dropna=True))
        if rows and unique_count == 0:
            empty_columns += 1
            findings.append(_finding(
                "Empty column", label, rows, "High",
                "Remove the column or populate it with meaningful data.",
            ))
        elif rows > 1 and unique_count == 1:
            constant_columns += 1
            findings.append(_finding(
                "Constant column", label, rows, "Low",
                "Check whether this field is useful; constant values may be valid by design.",
            ))

    for column in required_columns:
        if column not in df.columns:
            findings.append(_finding(
                "Required column missing", str(column), 1, "High",
                "Add this required field to the dataset.",
            ))
        else:
            positions = [i for i, name in enumerate(df.columns) if name == column]
            if len(positions) > 1:
                findings.append(_finding(
                    "Required rule ambiguous - duplicate column name", str(column), 0, "Low",
                    "Rename duplicate columns before applying column-specific rules.",
                ))
                continue
            series = df.iloc[:, positions[0]]
            missing_mask = series.isna() | series.map(_is_blank)
            count = int(missing_mask.sum())
            if count:
                findings.append(_finding(
                    "Required values missing", str(column), count, "High",
                    "Populate all records for this required field.",
                ))

    for column in email_columns:
        if column not in df.columns:
            findings.append(_finding(
                "Email validation skipped - column missing", str(column), 0, "Low",
                "Select an existing column or correct the column name.",
            ))
            continue
        positions = [i for i, name in enumerate(df.columns) if name == column]
        if len(positions) > 1:
            findings.append(_finding(
                "Email rule ambiguous - duplicate column name", str(column), 0, "Low",
                "Rename duplicate columns before applying column-specific rules.",
            ))
            continue
        series = df.iloc[:, positions[0]]
        invalid_mask = series.map(
            lambda value: False if pd.isna(value) or _is_blank(value)
            else not bool(EMAIL_PATTERN.fullmatch(str(value).strip()))
        )
        count = int(invalid_mask.sum())
        if count:
            findings.append(_finding(
                "Invalid email format", str(column), count, "Medium",
                "Review values against the expected email format. This check is syntactic only.",
            ))

    findings_df = pd.DataFrame(findings, columns=[
        "issue", "column", "count", "severity", "recommendation"
    ])

    total_cells = rows * columns
    completeness = max(0.0, 100.0 * (1 - missing_cells / total_cells)) if total_cells else 100.0
    uniqueness = max(0.0, 100.0 * (1 - duplicate_rows / rows)) if rows else 100.0
    structural_penalty = min(100.0, empty_columns * 25 + len(duplicated_names) * 25)
    structural_health = 100.0 - structural_penalty
    quality_score = round(0.50 * completeness + 0.30 * uniqueness + 0.20 * structural_health)

    return {
        "duplicate_rows": duplicate_rows,
        "missing_cells": missing_cells,
        "blank_string_cells": blank_string_cells,
        "empty_columns": empty_columns,
        "constant_columns": constant_columns,
        "completeness_score": round(completeness, 1),
        "uniqueness_score": round(uniqueness, 1),
        "structural_health_score": round(structural_health, 1),
        "quality_score": quality_score,
        "findings": findings_df,
    }
