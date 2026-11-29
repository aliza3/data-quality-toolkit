import pandas as pd
from src.quality_checks import run_quality_checks

def test_detects_duplicates_and_missing():
    df = pd.DataFrame({"name": ["A", "A", None], "age": [1, 1, 3]})
    result = run_quality_checks(df)
    assert result["duplicate_rows"] == 1
    assert result["missing_cells"] == 1
    assert not result["findings"].empty

def test_clean_data_has_no_findings():
    df = pd.DataFrame({"name": ["A", "B"], "age": [1, 2]})
    result = run_quality_checks(df)
    assert result["findings"].empty

def test_blank_strings_count_as_missing_and_quality_score_is_explained():
    df = pd.DataFrame({"name": ["A", "  "], "region": ["North", "North"]})
    result = run_quality_checks(df)
    assert result["blank_string_cells"] == 1
    assert result["missing_cells"] == 1
    assert result["completeness_score"] == 75.0
    assert result["quality_score"] < 100
    assert "Missing or blank values" in result["findings"]["issue"].tolist()

def test_flags_constant_column_as_low_severity():
    df = pd.DataFrame({"status": ["active", "active", "active"], "id": [1, 2, 3]})
    result = run_quality_checks(df)
    assert result["constant_columns"] == 1
    constant = result["findings"].query("issue == 'Constant column'").iloc[0]
    assert constant["severity"] == "Low"

def test_empty_dataframe_has_perfect_neutral_scores_and_no_crash():
    df = pd.DataFrame()
    result = run_quality_checks(df)
    assert result["quality_score"] == 100
    assert result["findings"].empty

def test_duplicate_column_labels_are_handled():
    df = pd.DataFrame([["x", "y"], ["z", "w"]], columns=["value", "value"])
    result = run_quality_checks(df)
    assert "Duplicate column names" in result["findings"]["issue"].tolist()
