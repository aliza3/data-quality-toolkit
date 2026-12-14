import pandas as pd


def filter_findings(
    findings: pd.DataFrame,
    severities: list[str] | None = None,
    columns: list[str] | None = None,
) -> pd.DataFrame:
    """Return findings matching the selected severities and columns.

    None means no filter for that dimension. The input frame is not modified.
    """
    filtered = findings.copy()
    if severities is not None:
        filtered = filtered.loc[filtered["severity"].isin(severities)]
    if columns is not None:
        filtered = filtered.loc[filtered["column"].isin(columns)]
    return filtered.reset_index(drop=True)
