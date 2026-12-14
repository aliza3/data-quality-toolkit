import streamlit as st
import pandas as pd
from src.quality_checks import run_quality_checks
from src.profiling import build_profile
from src.findings import filter_findings

st.set_page_config(page_title="Data Quality Toolkit", page_icon="🔎", layout="wide")
st.title("🔎 Data Quality Toolkit")
st.caption("Profile a CSV and review transparent, explainable data-quality checks.")

uploaded = st.file_uploader("Upload a CSV file", type=["csv"])
if uploaded:
    try:
        df = pd.read_csv(uploaded)
    except Exception as exc:
        st.error(f"Could not read the CSV: {exc}")
        st.stop()
else:
    st.info("Upload a CSV to analyze, or explore the included sample dataset.")
    df = pd.read_csv("sample_data/sample_customers.csv")

column_names = [str(name) for name in df.columns]
numeric_ranges = {}
allowed_values = {}
with st.sidebar:
    st.header("Custom validation rules")
    required_columns = st.multiselect(
        "Columns that must be present and populated",
        options=column_names,
        help="Selected fields are checked for missing columns and blank/null values.",
    )
    email_columns = st.multiselect(
        "Columns to validate as email addresses",
        options=column_names,
        help="A simple format check. It does not verify that an address exists.",
    )

    with st.expander("Numeric ranges"):
        st.caption("Set a minimum, maximum, or both. Leave a bound blank for no limit.")
        for index, column in enumerate(column_names):
            if st.checkbox(f"Set range for {column}", key=f"range_enabled_{index}"):
                lower_text = st.text_input(f"Minimum for {column}", key=f"range_min_{index}")
                upper_text = st.text_input(f"Maximum for {column}", key=f"range_max_{index}")
                try:
                    lower = float(lower_text) if lower_text.strip() else None
                    upper = float(upper_text) if upper_text.strip() else None
                    if lower is not None and upper is not None and lower > upper:
                        st.error(f"Minimum cannot exceed maximum for {column}.")
                    elif lower is not None or upper is not None:
                        numeric_ranges[column] = (lower, upper)
                except ValueError:
                    st.error(f"Enter numeric bounds for {column}, or leave them blank.")

    with st.expander("Allowed values"):
        st.caption("Enter comma-separated permitted values. Matching is case-sensitive; blank cells are ignored.")
        for index, column in enumerate(column_names):
            values_text = st.text_input(
                f"Allowed values for {column}",
                key=f"allowed_values_{index}",
                placeholder="e.g. active, pending, closed",
            )
            values = [value.strip() for value in values_text.split(",") if value.strip()]
            if values:
                allowed_values[column] = values

    st.caption("Custom findings are reported separately and do not affect the heuristic score.")

profile = build_profile(df)
checks = run_quality_checks(
    df,
    required_columns=required_columns,
    email_columns=email_columns,
    numeric_ranges=numeric_ranges,
    allowed_values=allowed_values,
)

st.subheader("Dataset overview")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Rows", f"{profile['rows']:,}")
c2.metric("Columns", profile["columns"])
c3.metric("Duplicate rows", checks["duplicate_rows"])
c4.metric("Missing / blank cells", f"{checks['missing_cells']:,}")

st.subheader("Quality score")
st.metric("Overall score", f"{checks['quality_score']}/100")
st.progress(checks["quality_score"] / 100)
st.caption("Heuristic score: completeness (50%), row uniqueness (30%), structural health (20%). It is illustrative, not an industry standard.")
score_cols = st.columns(3)
score_cols[0].metric("Completeness", f"{checks['completeness_score']}%")
score_cols[1].metric("Uniqueness", f"{checks['uniqueness_score']}%")
score_cols[2].metric("Structural health", f"{checks['structural_health_score']}%")

st.subheader("Data preview")
st.dataframe(df.head(100), use_container_width=True)

st.subheader("Column profile")
st.dataframe(profile["column_profile"], use_container_width=True)

st.subheader("Numeric distribution and outliers")
numeric_profile = profile["column_profile"].query("numeric_count > 0")
if numeric_profile.empty:
    st.info("No numeric values were available for distribution summaries.")
else:
    st.caption("Quartiles and outliers are calculated from numeric values, including numeric-looking text. Outliers use the 1.5 × IQR rule and are review signals, not automatic errors.")
    st.dataframe(
        numeric_profile[["column", "numeric_count", "minimum", "q1", "median", "mean", "q3", "maximum", "outlier_count"]],
        use_container_width=True,
    )
    st.bar_chart(numeric_profile.set_index("column")["outlier_count"])

mixed_mask = profile["column_profile"]["inferred_type_mix"].str.startswith("Mixed")
mixed_profile = profile["column_profile"].loc[mixed_mask]
if not mixed_profile.empty:
    st.subheader("Potentially inconsistent column types")
    st.dataframe(
        mixed_profile[["column", "inferred_type_mix", "numeric_parse_failures"]],
        use_container_width=True,
    )

st.subheader("Missing and blank values by column")
missing = profile["column_profile"][["column", "missing_count", "missing_percent"]]
st.bar_chart(missing.set_index("column")["missing_count"])

st.subheader("Quality findings")
all_findings = checks["findings"]
if all_findings.empty:
    st.success("No issues were detected by the current checks.")
else:
    severity_options = ["High", "Medium", "Low"]
    available_severities = [value for value in severity_options if value in all_findings["severity"].unique()]
    available_columns = sorted(all_findings["column"].dropna().astype(str).unique().tolist())
    filter_col1, filter_col2 = st.columns(2)
    with filter_col1:
        selected_severities = st.multiselect("Filter by severity", options=available_severities, default=available_severities, key="finding_severity_filter")
    with filter_col2:
        selected_columns = st.multiselect("Filter by column", options=available_columns, default=available_columns, key="finding_column_filter")
    visible_findings = filter_findings(all_findings, selected_severities, selected_columns)
    st.caption(f"Showing {len(visible_findings)} of {len(all_findings)} findings.")
    if visible_findings.empty:
        st.info("No findings match the selected filters. Adjust the filters to see other findings.")
    else:
        st.dataframe(visible_findings, use_container_width=True)

findings_csv = checks["findings"].to_csv(index=False).encode("utf-8")
st.download_button("Download findings CSV", findings_csv, "quality_findings.csv", "text/csv")

summary = pd.DataFrame([{
    "rows": profile["rows"],
    "columns": profile["columns"],
    "quality_score": checks["quality_score"],
    "completeness_score": checks["completeness_score"],
    "uniqueness_score": checks["uniqueness_score"],
    "structural_health_score": checks["structural_health_score"],
    "duplicate_rows": checks["duplicate_rows"],
    "missing_blank_cells": checks["missing_cells"],
    "custom_required_columns": ";".join(required_columns),
    "custom_email_columns": ";".join(email_columns),
    "numeric_ranges": repr(numeric_ranges),
    "allowed_values": repr(allowed_values),
}]).to_csv(index=False).encode("utf-8")
st.download_button("Download summary CSV", summary, "dataset_summary.csv", "text/csv")
