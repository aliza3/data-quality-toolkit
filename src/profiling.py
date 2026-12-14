import pandas as pd


def _is_blank(value) -> bool:
    return isinstance(value, str) and value.strip() == ""


def _numeric_values(series: pd.Series) -> tuple[pd.Series, int]:
    present = series[~(series.isna() | series.map(_is_blank))]
    numeric = pd.to_numeric(present, errors="coerce").dropna()
    failed = int(present.shape[0] - numeric.shape[0])
    return numeric, failed


def _type_mix(series: pd.Series) -> str:
    present = series[~(series.isna() | series.map(_is_blank))]
    kinds = set()
    for value in present:
        if isinstance(value, bool):
            kinds.add("boolean")
        elif pd.api.types.is_number(value):
            kinds.add("numeric")
        else:
            converted = pd.to_numeric(pd.Series([value]), errors="coerce").iloc[0]
            kinds.add("numeric" if pd.notna(converted) else "text")
    if len(kinds) > 1:
        return "Mixed: " + ", ".join(sorted(kinds))
    return next(iter(kinds), "empty")


def build_profile(df: pd.DataFrame) -> dict:
    """Return dataset-level and per-column profile information.

    Numeric-looking strings are included in numeric summaries. Outliers use
    the conventional 1.5 * IQR fences and are descriptive, not automatic errors.
    """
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
        numeric, numeric_parse_failures = _numeric_values(series)

        minimum = median = mean = maximum = q1 = q3 = None
        outlier_count = 0
        if not numeric.empty:
            minimum = float(numeric.min())
            median = float(numeric.median())
            mean = float(numeric.mean())
            maximum = float(numeric.max())
            q1 = float(numeric.quantile(0.25))
            q3 = float(numeric.quantile(0.75))
            iqr = q3 - q1
            lower_fence = q1 - 1.5 * iqr
            upper_fence = q3 + 1.5 * iqr
            outlier_count = int(((numeric < lower_fence) | (numeric > upper_fence)).sum())

        profile_rows.append({
            "column": str(col),
            "data_type": str(series.dtype),
            "inferred_type_mix": _type_mix(series),
            "numeric_parse_failures": numeric_parse_failures,
            "missing_count": missing_total,
            "missing_percent": round((missing_total / rows * 100) if rows else 0, 2),
            "unique_values": unique,
            "numeric_count": int(numeric.shape[0]),
            "minimum": minimum,
            "q1": q1,
            "median": median,
            "mean": mean,
            "q3": q3,
            "maximum": maximum,
            "outlier_count": outlier_count,
        })

    columns_in_profile = [
        "column", "data_type", "inferred_type_mix", "numeric_parse_failures",
        "missing_count", "missing_percent", "unique_values", "numeric_count",
        "minimum", "q1", "median", "mean", "q3", "maximum", "outlier_count",
    ]
    return {
        "rows": rows,
        "columns": columns,
        "column_profile": pd.DataFrame(profile_rows, columns=columns_in_profile),
    }
