import re
import pandas as pd

EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def _is_blank(value) -> bool:
    return isinstance(value, str) and value.strip() == ""


def _finding(issue, column, count, severity, recommendation):
    return {"issue": issue, "column": column, "count": count, "severity": severity, "recommendation": recommendation}


def run_quality_checks(
    df: pd.DataFrame,
    required_columns: list[str] | None = None,
    email_columns: list[str] | None = None,
    numeric_ranges: dict[str, tuple[float | None, float | None]] | None = None,
    allowed_values: dict[str, list[str]] | None = None,
) -> dict:
    """Run built-in and optional configurable checks.

    Score weights: completeness 50%, row uniqueness 30%, and structural health 20%.
    Custom rule findings do not affect the illustrative score.
    """
    findings = []
    rows, columns = df.shape
    required_columns = required_columns or []
    email_columns = email_columns or []
    numeric_ranges = numeric_ranges or {}
    allowed_values = allowed_values or {}

    duplicated_names = df.columns[df.columns.duplicated()].tolist()
    if duplicated_names:
        findings.append(_finding("Duplicate column names", ", ".join(map(str, duplicated_names)), len(duplicated_names), "High", "Rename duplicate columns so each field is uniquely identified."))

    duplicate_rows = int(df.duplicated().sum()) if rows else 0
    if duplicate_rows:
        findings.append(_finding("Duplicate rows", "(entire row)", duplicate_rows, "Medium", "Review repeated records; remove only if they are unintended."))

    missing_cells = empty_columns = constant_columns = blank_string_cells = 0
    for position, col in enumerate(df.columns):
        series = df.iloc[:, position]
        missing = int(series.isna().sum())
        blank_strings = int(series.map(_is_blank).sum())
        missing_total = missing + blank_strings
        missing_cells += missing_total
        blank_string_cells += blank_strings
        label = str(col)
        if missing_total:
            findings.append(_finding("Missing or blank values", label, missing_total, "Medium", "Review nulls and whitespace-only values; decide whether they are acceptable."))
        non_missing = series[~series.isna()]
        non_blank = non_missing[~non_missing.map(_is_blank)]
        unique_count = int(non_blank.nunique(dropna=True))
        if rows and unique_count == 0:
            empty_columns += 1
            findings.append(_finding("Empty column", label, rows, "High", "Remove the column or populate it with meaningful data."))
        elif rows > 1 and unique_count == 1:
            constant_columns += 1
            findings.append(_finding("Constant column", label, rows, "Low", "Check whether this field is useful; constant values may be valid by design."))

    def unique_column_position(column, rule_name):
        if column not in df.columns:
            findings.append(_finding(f"{rule_name} skipped - column missing", str(column), 0, "Low", "Select an existing column or correct the column name."))
            return None
        positions = [i for i, name in enumerate(df.columns) if name == column]
        if len(positions) > 1:
            findings.append(_finding(f"{rule_name} ambiguous - duplicate column name", str(column), 0, "Low", "Rename duplicate columns before applying column-specific rules."))
            return None
        return positions[0]

    for column in required_columns:
        position = unique_column_position(column, "Required rule")
        if position is None:
            continue
        count = int((df.iloc[:, position].isna() | df.iloc[:, position].map(_is_blank)).sum())
        if count:
            findings.append(_finding("Required values missing", str(column), count, "High", "Populate all records for this required field."))

    for column in email_columns:
        position = unique_column_position(column, "Email rule")
        if position is None:
            continue
        series = df.iloc[:, position]
        invalid = series.map(lambda value: False if pd.isna(value) or _is_blank(value) else not bool(EMAIL_PATTERN.fullmatch(str(value).strip())))
        count = int(invalid.sum())
        if count:
            findings.append(_finding("Invalid email format", str(column), count, "Medium", "Review values against the expected email format. This check is syntactic only."))

    for column, bounds in numeric_ranges.items():
        position = unique_column_position(column, "Numeric range rule")
        if position is None:
            continue
        lower, upper = bounds
        if lower is None and upper is None:
            continue
        series = df.iloc[:, position]
        present = ~(series.isna() | series.map(_is_blank))
        numeric = pd.to_numeric(series[present], errors="coerce")
        invalid = numeric.isna()
        if lower is not None:
            invalid |= numeric < lower
        if upper is not None:
            invalid |= numeric > upper
        count = int(invalid.sum())
        if count:
            range_label = f"{lower if lower is not None else '-∞'} to {upper if upper is not None else '∞'}"
            findings.append(_finding("Numeric value outside range or non-numeric", str(column), count, "Medium", f"Convert values to numbers and check the permitted range ({range_label})."))

    for column, permitted in allowed_values.items():
        position = unique_column_position(column, "Allowed values rule")
        if position is None:
            continue
        permitted_set = {str(value).strip() for value in permitted}
        if not permitted_set:
            continue
        series = df.iloc[:, position]
        present = ~(series.isna() | series.map(_is_blank))
        invalid = present & ~series.map(lambda value: str(value).strip() in permitted_set)
        count = int(invalid.sum())
        if count:
            findings.append(_finding("Value not in allowed list", str(column), count, "Medium", f"Use one of the configured values: {', '.join(sorted(permitted_set))}."))

    findings_df = pd.DataFrame(findings, columns=["issue", "column", "count", "severity", "recommendation"])
    total_cells = rows * columns
    completeness = max(0.0, 100.0 * (1 - missing_cells / total_cells)) if total_cells else 100.0
    uniqueness = max(0.0, 100.0 * (1 - duplicate_rows / rows)) if rows else 100.0
    structural_penalty = min(100.0, empty_columns * 25 + len(duplicated_names) * 25)
    structural_health = 100.0 - structural_penalty
    quality_score = round(0.50 * completeness + 0.30 * uniqueness + 0.20 * structural_health)
    return {
        "duplicate_rows": duplicate_rows, "missing_cells": missing_cells, "blank_string_cells": blank_string_cells,
        "empty_columns": empty_columns, "constant_columns": constant_columns,
        "completeness_score": round(completeness, 1), "uniqueness_score": round(uniqueness, 1),
        "structural_health_score": round(structural_health, 1), "quality_score": quality_score, "findings": findings_df,
    }
