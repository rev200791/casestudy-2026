# CET Enrolment Data Pipeline

This project ingests course enrolment data submitted by a Continuing Education and Training (CET) centre into SQLite.

The submission covers:
- Data ingestion
- Data-quality validation
- Bronze, Silver and Gold data-layer design
- Course prerequisite checking
- SQL reporting
- SageMaker inference optimisation
- Automated tests

## Repository structure
cet-enrolment-pipeline/
├── README.md
├── requirements.txt
├── data/
│   └── enrolments.csv
├── src/
│   ├── ingest.py
│   ├── database.py
│   └── validation.py
├── sql/
│   ├── schema.sql
│   └── prerequisite_violations.sql
├── tests/
│   ├── test_ingestion.py
│   └── test_prerequisites.sql
└── docs/
    ├── section_2_database_design.md
    ├── section_4_solution_design.md