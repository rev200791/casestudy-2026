from pathlib import Path
import pytest
from src.database import connect_database
from src.ingest import ingest_csv
from src.validation import (
    parse_course_date,
    validate_and_transform_row,
)

def test_parse_supported_date_formats():
    assert parse_course_date("15/01/2024") == "2024-01-15"
    assert parse_course_date("1/15/2024") == "2024-01-15"
    assert parse_course_date("20-Jan-24") == "2024-01-20"
    assert parse_course_date("25-Mar-24") == "2024-03-25"
    assert parse_course_date("2024-05-20") == "2024-05-20"

def test_invalid_date_is_rejected():
    with pytest.raises(ValueError):
        parse_course_date("2023-02-29")

def test_suspicious_historical_date_is_rejected():
    with pytest.raises(ValueError):
        parse_course_date("6/10/1900")

def test_participant_name_is_standardised():
    row = {
        "enrollment_id": "19",
        "participant_id": "P006",
        "participant_name": "Fiona W",
        "course_id": "2",
        "course_date": "22/04/2024",
        "amount": "600",
        "subsidy": "250",
        "credits_used": "350",
    }

    transformed = validate_and_transform_row(row)

    assert transformed["participant_name"] == "Fiona Wong"

def test_financial_values_must_balance():
    row = {
        "enrollment_id": "1",
        "participant_id": "P001",
        "participant_name": "Alice Tan",
        "course_id": "1",
        "course_date": "15/01/2024",
        "amount": "500",
        "subsidy": "200",
        "credits_used": "250",
    }

    with pytest.raises(ValueError):
        validate_and_transform_row(row)

def test_ingestion_separates_valid_and_rejected_rows(tmp_path: Path):
    csv_path = tmp_path / "enrolments.csv"
    database_path = tmp_path / "test.sqlite"

    csv_path.write_text(
        "\n".join(
            [
                (
                    "enrollment_id,participant_id,participant_name,"
                    "course_id,course_date,amount,subsidy,credits_used"
                ),
                "1,P001,Alice Tan,1,15/01/2024,500,200,300",
                "2,P002,Bob Lee,1,2023-02-29,500,250,250",
            ]
        ),
        encoding="utf-8",
    )

    summary = ingest_csv(
        csv_path=csv_path,
        database_path=database_path,
    )

    assert summary["bronze_count"] == 2
    assert summary["valid_count"] == 1
    assert summary["rejected_count"] == 1

    connection = connect_database(database_path)

    try:
        valid_count = connection.execute(
            "SELECT COUNT(*) FROM enrolments"
        ).fetchone()[0]

        rejected_count = connection.execute(
            "SELECT COUNT(*) FROM rejected_enrolments"
        ).fetchone()[0]

        bronze_count = connection.execute(
            "SELECT COUNT(*) FROM bronze_enrolments"
        ).fetchone()[0]

        assert valid_count == 1
        assert rejected_count == 1
        assert bronze_count == 2

    finally:
        connection.close()