import io
import logging
import pandas as pd
import streamlit as st
from cleaning import clean_dataframe

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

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
    """Process uploaded CSV file through cleaning pipeline."""
    try:
        raw_df = pd.read_csv(uploaded_file, dtype=str, keep_default_na=False)
        logger.info(f"File uploaded: {uploaded_file.name} ({len(raw_df)} rows)")
        
        clean_df, report = clean_dataframe(raw_df)
        st.session_state.master_df = clean_df
        st.session_state.report = report
        st.session_state.source_filename = uploaded_file.name
        
        logger.info(f"File processed successfully: {report.rows_out} rows after cleaning")
    except ValueError as e:
        logger.error(f"Data validation error: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error processing file: {str(e)}")
        raise

st.title("Student Data Pipeline")
st.caption("Clean, filter, and shortlist student data")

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
    except ValueError as e:
        st.error(f"Data Format Error: {str(e)}")
        st.info("Required columns: Name, Gender, Grade, Math, Science, English, Total")
        st.session_state.master_df = None
    except Exception as e:
        st.error(f"Error processing file: {str(e)}")
        st.session_state.master_df = None

if st.session_state.master_df is None:
    st.info("Please upload a CSV file to proceed.")
    st.stop()

df = st.session_state.master_df
report = st.session_state.report

if report is None:
    st.info("Upload a CSV file to proceed")
    st.stop()

st.header("1. Cleaned Data")

with st.expander("Cleaning Summary", expanded=False):
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Rows Input", report.rows_in)
    col2.metric("Rows Output", report.rows_out)
    col3.metric("Duplicates Removed", report.duplicates_removed)
    col4.metric(
        "Rows Dropped",
        report.rows_dropped_missing + report.rows_dropped_invalid_grade + report.rows_dropped_invalid_marks
    )

    st.markdown(
        f"""
        **Normalization Details:**
        - Names Normalised: `{report.names_normalised}`
        - Genders Normalised: `{report.genders_normalised}`
        - Grades Normalised: `{report.grades_normalised}`
        - Units Stripped from Marks: `{report.marks_had_units_stripped}`
        - Marks Clipped (0-100): `{report.marks_clipped_out_of_range}`
        - Totals Recalculated: `{report.totals_recalculated}`
        """
    )

st.subheader("Student Status")
search_term = st.text_input("Search by name", "")

if search_term:
    filtered_df = df[df["Name"].str.contains(search_term, case=False, na=False)]
else:
    filtered_df = df

edited_df = st.data_editor(
    filtered_df,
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

st.header("2. Shortlist")

with st.sidebar:
    st.subheader("Settings")
    min_score = st.slider(
        "Minimum Total Score",
        min_value=0,
        max_value=300,
        value=150,
        step=5,
        help="Set the minimum score threshold for student shortlist"
    )

active_students = df[df["Status"] == "Active"]
shortlist = active_students[active_students["Total"] >= min_score].sort_values("Total", ascending=False)

metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
metric_col1.metric("Shortlisted Students", len(shortlist))
metric_col2.metric("Avg Total", f"{shortlist['Total'].mean():.1f}" if len(shortlist) else "N/A")
metric_col3.metric("Avg Math", f"{shortlist['Math'].mean():.1f}" if len(shortlist) else "N/A")
metric_col4.metric(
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
export_df = shortlist.drop(columns=["Status"])
export_df.to_csv(csv_buffer, index=False)
csv_data = csv_buffer.getvalue()

st.info(f"{len(export_df)} students selected for export (min score: {min_score})")
st.download_button(
    label="Download CSV",
    data=csv_data,
    file_name=f"shortlist_min_{min_score}.csv",
    mime="text/csv"
)
logger.info(f"Shortlist exported: {len(export_df)} students with min score {min_score}")