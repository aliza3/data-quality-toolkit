import pandas as pd

from src.findings import filter_findings


def sample_findings():
    return pd.DataFrame([
        {"issue": "Missing", "column": "email", "count": 2, "severity": "High", "recommendation": "Review"},
        {"issue": "Duplicates", "column": "(entire row)", "count": 1, "severity": "Medium", "recommendation": "Review"},
        {"issue": "Constant", "column": "status", "count": 5, "severity": "Low", "recommendation": "Review"},
    ])


def test_filter_findings_by_severity_and_column_together():
    result = filter_findings(sample_findings(), ["High", "Low"], ["status", "email"])
    assert result["issue"].tolist() == ["Missing", "Constant"]


def test_empty_filter_selections_return_no_findings():
    assert filter_findings(sample_findings(), [], None).empty


def test_none_filters_preserve_all_findings_without_mutating_input():
    findings = sample_findings()
    result = filter_findings(findings)
    assert len(result) == 3
    assert result is not findings
    assert list(result.columns) == list(findings.columns)
