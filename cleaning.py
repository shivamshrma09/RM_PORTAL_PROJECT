from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from typing import Optional

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = ["Name", "Gender", "Grade", "Math", "Science", "English", "Total"]
MARK_MIN, MARK_MAX = 0, 100
GRADE_MIN, GRADE_MAX = 1, 12


@dataclass
class CleaningReport:
    """Report summarizing data cleaning operations."""
    rows_in: int = 0
    rows_out: int = 0
    duplicates_removed: int = 0
    rows_dropped_missing: int = 0
    rows_dropped_invalid_marks: int = 0
    rows_dropped_invalid_grade: int = 0
    names_normalised: int = 0
    genders_normalised: int = 0
    grades_normalised: int = 0
    marks_had_units_stripped: int = 0
    marks_clipped_out_of_range: int = 0
    totals_recalculated: int = 0
    warnings: list = field(default_factory=list)


def _strip_all(df: pd.DataFrame) -> pd.DataFrame:
    """Strip whitespace from all string columns."""
    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].astype(str).str.strip()
    return df


def _clean_name(raw: str) -> Optional[str]:
    """Normalize student name: title case, remove special chars."""
    if raw is None:
        return None
    s = str(raw).strip()
    s = re.sub(r"""['"“”‘’]""", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    if not s or s.lower() in {"nan", "none", "null", "na", "n/a"}:
        return None
    return s.title()


_GENDER_MAP = {
    "m": "Male", "male": "Male", "1": "Male", "boy": "Male",
    "f": "Female", "female": "Female", "0": "Female", "girl": "Female",
}


def _clean_gender(raw: str) -> Optional[str]:
    """Map gender variations to standard format (Male/Female)."""
    if raw is None:
        return None
    key = str(raw).strip().lower()
    return _GENDER_MAP.get(key)


def _clean_grade(raw) -> Optional[int]:
    """Extract grade as integer from various formats."""
    if raw is None:
        return None
    match = re.search(r"\d+", str(raw))
    if not match:
        return None
    val = int(match.group())
    return val if GRADE_MIN <= val <= GRADE_MAX else None


def _clean_mark(raw, report: CleaningReport) -> Optional[float]:
    """Parse marks, strip units (e.g. '82 marks' -> 82), clip to 0-100."""
    if raw is None:
        return None
    s = str(raw).strip()
    match = re.search(r"-?\d+\.?\d*", s)
    if not match:
        return None

    if re.search(r"[a-zA-Z]", s):
        report.marks_had_units_stripped += 1

    val = float(match.group())
    if val < MARK_MIN or val > MARK_MAX:
        report.marks_clipped_out_of_range += 1
        val = float(np.clip(val, MARK_MIN, MARK_MAX))
    return val


def clean_dataframe(df_raw: pd.DataFrame) -> tuple[pd.DataFrame, CleaningReport]:
    """
    Execute complete data cleaning pipeline on raw student data.
    
    Steps: validation, normalization, parsing, deduplication, StudentID assignment.
    """
    report = CleaningReport(rows_in=len(df_raw))

    if df_raw.empty:
        raise ValueError("Input CSV is empty")
    
    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df_raw.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {', '.join(missing_cols)}")
    
    logger.info(f"Starting data cleaning: {len(df_raw)} rows, {len(df_raw.columns)} columns")

    df = df_raw.copy()
    df = _strip_all(df)

    original_names = df["Name"].astype(str)
    df["Name"] = df["Name"].apply(_clean_name)
    report.names_normalised = int((original_names.str.strip() != df["Name"].astype(str)).sum())

    original_gender = df["Gender"].astype(str)
    df["Gender"] = df["Gender"].apply(_clean_gender)
    report.genders_normalised = int((original_gender != df["Gender"].astype(str)).sum())

    original_grade = df["Grade"].astype(str)
    df["Grade"] = df["Grade"].apply(_clean_grade)
    report.grades_normalised = int((original_grade != df["Grade"].astype(str)).sum())

    for col in ["Math", "Science", "English"]:
        df[col] = df[col].apply(lambda v: _clean_mark(v, report))

    invalid_grade_mask = df["Grade"].isna()
    report.rows_dropped_invalid_grade = int(invalid_grade_mask.sum())

    invalid_marks_mask = df[["Math", "Science", "English"]].isna().any(axis=1)
    report.rows_dropped_invalid_marks = int(invalid_marks_mask.sum())

    missing_core_mask = df["Name"].isna() | df["Gender"].isna()
    report.rows_dropped_missing = int(missing_core_mask.sum())

    drop_mask = invalid_grade_mask | invalid_marks_mask | missing_core_mask
    df = df.loc[~drop_mask].copy()

    recomputed_total = df["Math"] + df["Science"] + df["English"]
    original_total = pd.to_numeric(df["Total"], errors="coerce")
    report.totals_recalculated = int((original_total != recomputed_total).sum())
    df["Total"] = recomputed_total

    dedup_subset = ["Name", "Gender", "Grade", "Math", "Science", "English"]
    before_dedup = len(df)
    df = df.drop_duplicates(subset=dedup_subset, keep="first")
    report.duplicates_removed = before_dedup - len(df)

    df["Grade"] = df["Grade"].astype(int)
    df["Math"] = df["Math"].astype(int)
    df["Science"] = df["Science"].astype(int)
    df["English"] = df["English"].astype(int)
    df["Total"] = df["Total"].astype(int)
    df = df.reset_index(drop=True)
    
    df.insert(0, "StudentID", [f"S{i+1:05d}" for i in range(len(df))])
    df["Status"] = "Active"

    report.rows_out = len(df)
    
    logger.info(f"Cleaning complete: {report.rows_in} rows in → {report.rows_out} rows out")
    logger.info(f"Removed: {report.duplicates_removed} duplicates, {report.rows_dropped_missing + report.rows_dropped_invalid_grade + report.rows_dropped_invalid_marks} invalid rows")
    
    return df, report