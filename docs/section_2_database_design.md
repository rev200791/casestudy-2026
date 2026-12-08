## 1. Design objectives
The database should:
- Preserve the original source records.
- Separate raw, validated and analytical data.
- Support auditability and replay.
- Make data-quality failures visible.
- Support prerequisite checking.
- Support participant and course-level reporting.
- Avoid repeatedly parsing JSON for analytical queries.

## 2. Bronze layer
The Bronze layer stores the input CSV exactly as submitted by the CET centre.

Example table:

```sql
CREATE TABLE bronze_enrolments (
    ingestion_id INTEGER PRIMARY KEY AUTOINCREMENT,
    raw_row TEXT NOT NULL,
    source_file TEXT NOT NULL,
    loaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);