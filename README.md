```markdown
# Student Data Pipeline

A Streamlit web application to automatically clean raw student datasets, filter candidate shortlists using custom score thresholds, manage student eligibility status, and export the processed results.

## Overview

The application processes raw student data, executes structured data normalization rules, and provides an interactive interface to evaluate candidate metrics in real time.


---

## Key Features

* **CSV Ingestion & Auto-Cleaning:** Ingests raw CSV data and executes background processing automatically upon upload.
* **Score Filtering & Dynamic Metrics:** Allows filtering candidates by total score requirements while computing aggregate score averages instantly.
* **Real-time Status Management:** Interactively update candidate status between Active and Debarred without triggering full dataset re-uploads.
* **CSV Shortlist Export:** Export filtered candidates directly as downloadable CSV files.

---

## Local Development Setup

### 1. Clone the Repository
```bash
git clone https://github.com/shivamshrma09/RM_PORTAL_PROJECT
cd rm-student-pipeline

```

### 3. Install Dependencies

```bash
pip install -r requirements.txt

```

### 4. Run the Application

```bash
streamlit run app.py

```

The application will launch locally at `http://localhost:8501`.

---

## Data Processing Pipeline

All cleaning routines are modularized inside `cleaning.py` and run through the following sequence:

1. **Schema Validation:** Verifies the presence of required attributes (`Name`, `Gender`, `Grade`, `Math`, `Science`, `English`, `Total`).
2. **String Trimming:** Trims extra whitespace across all textual fields.
3. **Name Cleaning:** Removes stray quotation marks and standardizes names into Title Case format.
4. **Gender Mapping:** Normalizes variations (`m`, `male`, `1`, `f`, `female`, `0`) to uniform standard values (`Male`/`Female`).
5. **Grade Extraction:** Parses integer values from string entries and enforces standard range bounds (1 to 12).
6. **Score Parsing:** Strips text units (e.g., converting `"82 marks"` to `82`) and clips values outside the valid range of 0 to 100.
7. **Invalid Row Filtering:** Safely drops rows with missing identity fields or invalid grade and mark formats.
8. **Total Recalculation:** Recomputes `Total = Math + Science + English` to correct raw data discrepancies.
9. **Deduplication:** Filters out redundant student entries matching existing records across identity and mark columns.
10. **ID Generation:** Assigns unique, non-volatile `StudentID` identifiers to track real-time status updates reliably.

---

## Project Structure

```text
.
├── app.py              
├── cleaning.py         
├── requirements.txt    
└── README.md           

```

---

## Deployment

[Live Application]()

```

```