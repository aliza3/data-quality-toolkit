import pandas as pd

from src.profiling import build_profile


def test_profile_counts_rows_columns_and_missing():
    df = pd.DataFrame({"name": ["A", None], "age": [10, 11]})
    profile = build_profile(df)
    assert profile["rows"] == 2
    assert profile["columns"] == 2
    name_row = profile["column_profile"].query("column == 'name'").iloc[0]
    assert name_row["missing_count"] == 1
    assert name_row["missing_percent"] == 50.0


def test_profile_counts_whitespace_as_missing():
    df = pd.DataFrame({"field": ["hello", "   ", None]})
    profile = build_profile(df)
    row = profile["column_profile"].iloc[0]
    assert row["missing_count"] == 2
    assert row["missing_percent"] == 66.67
    assert row["unique_values"] == 1


def test_numeric_profile_includes_distribution_and_iqr_outliers():
    df = pd.DataFrame({"amount": [10, 11, 12, 13, 14, 100]})
    row = build_profile(df)["column_profile"].iloc[0]
    assert row["numeric_count"] == 6
    assert row["minimum"] == 10.0
    assert row["median"] == 12.5
    assert row["maximum"] == 100.0
    assert row["outlier_count"] == 1
    assert row["inferred_type_mix"] == "numeric"


def test_numeric_strings_are_included_and_text_mixtures_are_flagged():
    df = pd.DataFrame({"quantity": ["1", "2.5", "unknown", None, ""]})
    row = build_profile(df)["column_profile"].iloc[0]
    assert row["numeric_count"] == 2
    assert row["numeric_parse_failures"] == 1
    assert row["inferred_type_mix"] == "Mixed: numeric, text"
    assert row["minimum"] == 1.0
    assert row["maximum"] == 2.5


def test_profile_handles_empty_and_all_missing_columns():
    df = pd.DataFrame({"empty": [None, " ", None]})
    row = build_profile(df)["column_profile"].iloc[0]
    assert row["inferred_type_mix"] == "empty"
    assert row["numeric_count"] == 0
    assert row["outlier_count"] == 0
    assert pd.isna(row["minimum"])
