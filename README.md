```markdown
# Student Data Pipeline

Streamlit web application for cleaning raw student datasets, filtering candidates by score thresholds, managing eligibility status, and exporting results.

## Overview

Process raw student data with automated cleaning, filter by minimum scores, toggle active/debarred status in real-time, and download shortlisted results.

## Key Features

* **Auto-Cleaning:** Normalize names, genders, grades, and scores from raw CSV
* **Score Filtering:** Real-time filtering by minimum total score
* **Status Management:** Toggle student status (Active/Debarred) without re-upload
* **Live Statistics:** Count and average scores update instantly
* **CSV Export:** Download filtered shortlist with StudentID tracking
* **Full Logging:** Audit trail of all operations

## Quick Start

### 1. Clone Repository
```bash
git clone https://github.com/shivamshrma09/RM_PORTAL_PROJECT
cd rm-student-pipeline
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Application
```bash
streamlit run app.py
```

Application launches at `http://localhost:8501`

---

## Input CSV Format

The input CSV must contain the following **required columns**:

| Column | Type | Format | Example |
|--------|------|--------|---------|
| Name | Text | Any format (will be normalized) | John Doe, john doe, JOHN |
| Gender | Text | m/male/f/female (case-insensitive) | Male, Female, M, F |
| Grade | Text/Number | Integer 1-12 | 10, 11, 12 |
| Math | Number | 0-100 (units like "82 marks" accepted) | 85, 92.5, 88 |
| Science | Number | 0-100 | 78, 90, 75 |
| English | Number | 0-100 | 88, 85, 92 |
| Total | Number | Will be recalculated | Any value |

### Sample Input CSV
```csv
Name,Gender,Grade,Math,Science,English,Total
John Doe,Male,10,85,78,88,251
Jane Smith,Female,11,92,90,85,267
Raj Kumar,M,10,88 marks,92,91,271
```

**What the app does:**
- Normalizes names to Title Case
- Maps gender variations (m/f/1/0/male/female) to standard format
- Strips text units from marks (e.g., "82 marks" → 82)
- Clips marks to 0-100 range
- Recalculates totals as Math + Science + English
- Removes duplicates and invalid rows

---

## Data Processing Pipeline

The cleaning process includes:

1. **Validation** - Checks for required columns and non-empty data
2. **Trimming** - Removes whitespace from all text fields
3. **Name Normalization** - Title case, removes special characters
4. **Gender Mapping** - Converts variations (m/f/1/0/male/female) to standard format
5. **Grade Extraction** - Parses integers and validates range (1-12)
6. **Score Parsing** - Strips text units, clips to 0-100 range
7. **Invalid Row Filtering** - Removes rows with missing or invalid data
8. **Total Recalculation** - Recomputes as Math + Science + English
9. **Deduplication** - Removes exact duplicates based on core fields
10. **ID Assignment** - Generates unique StudentID for tracking

---

## Usage Workflow

1. **Upload CSV** - Select and upload raw student data file
2. **Review Cleaning Summary** - Inspect metrics showing rows processed and normalized
3. **Manage Status** - Search students and toggle Active/Debarred status
4. **Set Score Threshold** - Adjust minimum score slider in sidebar
5. **View Shortlist** - Filtered results update in real-time
6. **Download** - Export shortlist as CSV

## Deployment

Deploy to Streamlit Community Cloud:
```bash
streamlit run app.py
```

For production deployment to cloud platforms (Hugging Face Spaces, Render):
- Ensure Python 3.8+
- Install dependencies: `pip install -r requirements.txt`
- Set environment variable: `STREAMLIT_SERVER_HEADLESS=true`

## Architecture

- **app.py** - Streamlit UI and session state management
- **cleaning.py** - Data cleaning pipeline and validation
- **requirements.txt** - Python package dependencies

### Data Flow
```
CSV Upload → CSV Read → Data Cleaning → Session State → 
Status Toggle → Live Filtering → CSV Export
```

## Testing

Download sample data from the [dataset spreadsheet](https://docs.google.com/spreadsheets/d/1LvSdqK6Xg4OZ3pImEzPPsUzPf0fvIjILOV9mJtszASY/edit?gid=0#gid=0)

Test the following:
- Upload CSV and verify cleaning summary
- Toggle student status (Active/Debarred)
- Adjust score threshold and verify real-time updates
- Download shortlist and verify StudentID is included

## Performance

- Data cleaning: O(n) where n = rows
- Deduplication: O(n log n)
- Export: O(n)
- Real-time status updates: Instant

```

```