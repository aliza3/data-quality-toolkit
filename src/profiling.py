import pandas as pd


def _is_blank(value) -> bool:
    return isinstance(value, str) and value.strip() == ""


def build_profile(df: pd.DataFrame) -> dict:
    """Return dataset-level and per-column profile information."""
    rows, columns = df.shape
    profile_rows = []

    for position, col in enumerate(df.columns):
        series = df.iloc[:, position]
        missing = int(series.isna().sum())
        blanks = int(series.map(_is_blank).sum())
        missing_total = missing + blanks
        non_missing = series[~series.isna()]
        non_blank = non_missing[~non_missing.map(_is_blank)]
        unique = int(non_blank.nunique(dropna=True))
        profile_rows.append({
            "column": str(col),
            "data_type": str(series.dtype),
            "missing_count": missing_total,
            "missing_percent": round((missing_total / rows * 100) if rows else 0, 2),
            "unique_values": unique,
        })

    return {
        "rows": rows,
        "columns": columns,
        "column_profile": pd.DataFrame(profile_rows, columns=[
            "column", "data_type", "missing_count", "missing_percent", "unique_values"
        ]),
    }
