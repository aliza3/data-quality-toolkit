import pandas as pd


def _is_blank(value) -> bool:
    return isinstance(value, str) and value.strip() == ""


def run_quality_checks(df: pd.DataFrame) -> dict:
    """Run transparent dataset checks and return findings plus a simple score.

    Score weights: completeness 50%, row uniqueness 30%, and structural health 20%.
    This score is an illustrative heuristic, not a universal quality standard.
    """
    findings = []
    rows, columns = df.shape

    duplicated_names = df.columns[df.columns.duplicated()].tolist()
    if duplicated_names:
        findings.append({
            "issue": "Duplicate column names",
            "column": ", ".join(map(str, duplicated_names)),
            "count": len(duplicated_names),
            "severity": "High",
            "recommendation": "Rename duplicate columns so each field is uniquely identified.",
        })

    duplicate_rows = int(df.duplicated().sum()) if rows else 0
    if duplicate_rows:
        findings.append({
            "issue": "Duplicate rows",
            "column": "(entire row)",
            "count": duplicate_rows,
            "severity": "Medium",
            "recommendation": "Review repeated records; remove only if they are unintended.",
        })

    missing_cells = 0
    empty_columns = 0
    constant_columns = 0
    blank_string_cells = 0

    # Use positional access so duplicate column labels do not break the checks.
    for position, col in enumerate(df.columns):
        series = df.iloc[:, position]
        missing = int(series.isna().sum())
        blank_strings = int(series.map(_is_blank).sum())
        missing_total = missing + blank_strings
        missing_cells += missing_total
        blank_string_cells += blank_strings

        label = str(col)
        if missing_total:
            findings.append({
                "issue": "Missing or blank values",
                "column": label,
                "count": missing_total,
                "severity": "Medium",
                "recommendation": "Review nulls and whitespace-only values; decide whether they are acceptable.",
            })

        non_missing = series[~series.isna()]
        non_blank = non_missing[~non_missing.map(_is_blank)]
        unique_count = int(non_blank.nunique(dropna=True))
        if rows and unique_count == 0:
            empty_columns += 1
            findings.append({
                "issue": "Empty column",
                "column": label,
                "count": rows,
                "severity": "High",
                "recommendation": "Remove the column or populate it with meaningful data.",
            })
        elif rows > 1 and unique_count == 1:
            constant_columns += 1
            findings.append({
                "issue": "Constant column",
                "column": label,
                "count": rows,
                "severity": "Low",
                "recommendation": "Check whether this field is useful; constant values may be valid by design.",
            })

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
