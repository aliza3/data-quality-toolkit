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
    result = run_quality_checks(pd.DataFrame())
    assert result["quality_score"] == 100
    assert result["findings"].empty


def test_duplicate_column_labels_are_handled():
    df = pd.DataFrame([["x", "y"], ["z", "w"]], columns=["value", "value"])
    result = run_quality_checks(df)
    assert "Duplicate column names" in result["findings"]["issue"].tolist()


def test_required_column_missing_and_required_values_missing():
    df = pd.DataFrame({"name": ["Ada", " "], "age": [30, 40]})
    result = run_quality_checks(df, required_columns=["name", "email"])
    issue_types = result["findings"]["issue"].tolist()
    assert "Required values missing" in issue_types
    assert "Required rule skipped - column missing" in issue_types
    assert result["findings"].query("issue == 'Required values missing'")["count"].iloc[0] == 1


def test_email_rule_flags_invalid_nonblank_values_but_ignores_blanks():
    df = pd.DataFrame({"email": ["good@example.com", "bad-email", "", None, "also@bad"]})
    result = run_quality_checks(df, email_columns=["email"])
    invalid = result["findings"].query("issue == 'Invalid email format'")
    assert invalid["count"].iloc[0] == 2


def test_custom_rules_do_not_change_base_quality_score():
    df = pd.DataFrame({"email": ["bad", "bad"]})
    baseline = run_quality_checks(df)
    configured = run_quality_checks(
        df,
        required_columns=["email"],
        email_columns=["email"],
        numeric_ranges={"email": (0, 10)},
        allowed_values={"email": ["good"]},
    )
    assert baseline["quality_score"] == configured["quality_score"]


def test_column_rules_warn_if_duplicate_column_name_makes_rule_ambiguous():
    df = pd.DataFrame([["valid@example.com", "bad"], ["x", "y"]], columns=["email", "email"])
    result = run_quality_checks(
        df,
        email_columns=["email"],
        numeric_ranges={"email": (0, 10)},
        allowed_values={"email": ["valid@example.com"]},
    )
    issue_types = result["findings"]["issue"].tolist()
    assert "Email rule ambiguous - duplicate column name" in issue_types
    assert "Numeric range rule ambiguous - duplicate column name" in issue_types
    assert "Allowed values rule ambiguous - duplicate column name" in issue_types


def test_numeric_range_flags_out_of_range_and_non_numeric_but_ignores_blanks():
    df = pd.DataFrame({"age": [17, 25, 81, "unknown", "", None]})
    result = run_quality_checks(df, numeric_ranges={"age": (18, 80)})
    finding = result["findings"].query("issue == 'Numeric value outside range or non-numeric'")
    assert finding["count"].iloc[0] == 3


def test_numeric_range_supports_one_sided_bounds_and_empty_bounds_are_noop():
    df = pd.DataFrame({"score": [0, 50, 100]})
    lower_only = run_quality_checks(df, numeric_ranges={"score": (50, None)})
    assert lower_only["findings"].query(
        "issue == 'Numeric value outside range or non-numeric'"
    )["count"].iloc[0] == 1
    no_bounds = run_quality_checks(df, numeric_ranges={"score": (None, None)})
    assert no_bounds["findings"].empty


def test_allowed_values_is_case_sensitive_and_ignores_blank_cells():
    df = pd.DataFrame({"status": ["active", "pending", "Active", "", None]})
    result = run_quality_checks(df, allowed_values={"status": ["active", "pending"]})
    finding = result["findings"].query("issue == 'Value not in allowed list'")
    assert finding["count"].iloc[0] == 1


def test_configured_rule_for_missing_column_is_reported_without_crashing():
    df = pd.DataFrame({"age": [20, 30]})
    result = run_quality_checks(
        df,
        numeric_ranges={"height": (100, 220)},
        allowed_values={"country": ["Canada"]},
    )
    issue_types = result["findings"]["issue"].tolist()
    assert "Numeric range rule skipped - column missing" in issue_types
    assert "Allowed values rule skipped - column missing" in issue_types
