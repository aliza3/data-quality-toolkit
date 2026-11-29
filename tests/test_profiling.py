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
