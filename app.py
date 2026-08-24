import io
import pandas as pd
import streamlit as st
from cleaning import clean_dataframe

st.set_page_config(
    page_title="Student Data Pipeline",
    layout="wide"
)

if "master_df" not in st.session_state:
    st.session_state.master_df = None
if "report" not in st.session_state:
    st.session_state.report = None
if "source_filename" not in st.session_state:
    st.session_state.source_filename = None

def load_file(uploaded_file):
    raw_df = pd.read_csv(uploaded_file, dtype=str, keep_default_na=False)
    clean_df, report = clean_dataframe(raw_df)
    st.session_state.master_df = clean_df
    st.session_state.report = report
    st.session_state.source_filename = uploaded_file.name

st.title("Student Data Pipeline")
st.caption("Upload raw CSV to clean data, filter by threshold, and update student status.")

uploaded_file = st.file_uploader(
    "Upload raw student CSV",
    type=["csv"]
)

if uploaded_file is not None and (
    st.session_state.source_filename != uploaded_file.name
    or st.session_state.master_df is None
):
    try:
        load_file(uploaded_file)
        st.success(f"File '{uploaded_file.name}' processed successfully.")
    except Exception as e:
        st.error(str(e))
        st.session_state.master_df = None

if st.session_state.master_df is None:
    st.info("Please upload a CSV file to proceed.")
    st.stop()

df = st.session_state.master_df
report = st.session_state.report

st.header("1. Cleaned Dataset")

with st.expander("Cleaning Summary", expanded=False):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Rows Input", report.rows_in)
    c2.metric("Rows Output", report.rows_out)
    c3.metric("Duplicates Removed", report.duplicates_removed)
    c4.metric(
        "Rows Dropped",
        report.rows_dropped_missing + report.rows_dropped_invalid_grade + report.rows_dropped_invalid_marks
    )

    st.markdown(
        f"""
        - Names Normalised: `{report.names_normalised}`
        - Genders Normalised: `{report.genders_normalised}`
        - Grades Normalised: `{report.grades_normalised}`
        - Units Stripped from Marks: `{report.marks_had_units_stripped}`
        - Marks Clipped (0-100): `{report.marks_clipped_out_of_range}`
        - Totals Recalculated: `{report.totals_recalculated}`
        """
    )

st.subheader("Manage Student Status")
search = st.text_input("Search by name", "")
display_df = df if not search else df[df["Name"].str.contains(search, case=False, na=False)]

edited_df = st.data_editor(
    display_df,
    key="student_editor",
    width="stretch",
    height=400,
    hide_index=True,
    disabled=["StudentID", "Name", "Gender", "Grade", "Math", "Science", "English", "Total"],
    column_config={
        "Status": st.column_config.SelectboxColumn(
            "Status",
            options=["Active", "Debarred"],
            required=True
        ),
        "StudentID": st.column_config.TextColumn("Student ID", width="small"),
    },
)

if not edited_df.empty:
    status_updates = edited_df.set_index("StudentID")["Status"]
    st.session_state.master_df.loc[
        st.session_state.master_df["StudentID"].isin(status_updates.index), "Status"
    ] = st.session_state.master_df["StudentID"].map(status_updates).dropna()

df = st.session_state.master_df

active_count = int((df["Status"] == "Active").sum())
debarred_count = int((df["Status"] == "Debarred").sum())
st.caption(f"Active: {active_count} | Debarred: {debarred_count}")

st.header("2. Filtering & Shortlist")

min_score = st.number_input(
    "Minimum Total Score",
    min_value=0,
    max_value=300,
    value=150,
    step=1
)

active_df = df[df["Status"] == "Active"]
shortlist = active_df[active_df["Total"] >= min_score].sort_values("Total", ascending=False)

s1, s2, s3, s4 = st.columns(4)
s1.metric("Shortlisted Students", len(shortlist))
s2.metric("Avg Total", f"{shortlist['Total'].mean():.1f}" if len(shortlist) else "N/A")
s3.metric("Avg Math", f"{shortlist['Math'].mean():.1f}" if len(shortlist) else "N/A")
s4.metric(
    "Avg Sci / Eng",
    f"{shortlist['Science'].mean():.1f} / {shortlist['English'].mean():.1f}" if len(shortlist) else "N/A"
)

st.dataframe(
    shortlist.drop(columns=["Status"]),
    width="stretch",
    hide_index=True
)

st.subheader("Export")
csv_buffer = io.StringIO()
shortlist.drop(columns=["Status"]).to_csv(csv_buffer, index=False)
st.download_button(
    label="Download Shortlist (CSV)",
    data=csv_buffer.getvalue(),
    file_name=f"shortlist_min_{min_score}.csv",
    mime="text/csv"
)