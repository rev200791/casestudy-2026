from __future__ import annotations
import csv
import json
from pathlib import Path

from src.database import (
    connect_database,
    initialise_database,
    refresh_gold_tables,
)
from src.validation import validate_and_transform_row


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CSV_PATH = PROJECT_ROOT / "data" / "enrolments.csv"
DEFAULT_DATABASE_PATH = PROJECT_ROOT / "cet_enrolments.sqlite"

def insert_bronze_row(
    connection,
    raw_row: dict[str, str],
    source_file: str,
) -> None:
    connection.execute(
        """
        INSERT INTO bronze_enrolments (
            raw_row,
            source_file
        )
        VALUES (?, ?)
        """,
        (
            json.dumps(raw_row, ensure_ascii=False),
            source_file,
        ),
    )


def insert_rejected_row(
    connection,
    raw_row: dict[str, str],
    reason: str,
    source_file: str,
) -> None:
    connection.execute(
        """
        INSERT INTO rejected_enrolments (
            raw_row,
            rejection_reason,
            source_file
        )
        VALUES (?, ?, ?)
        """,
        (
            json.dumps(raw_row, ensure_ascii=False),
            reason,
            source_file,
        ),
    )

def insert_silver_row(
    connection,
    transformed_row: dict,
    source_file: str,
) -> None:
    connection.execute(
        """
        INSERT OR REPLACE INTO enrolments (
            enrollment_id,
            participant_id,
            participant_name,
            course_id,
            course_date,
            amount,
            subsidy,
            credits_used,
            source_file
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            transformed_row["enrollment_id"],
            transformed_row["participant_id"],
            transformed_row["participant_name"],
            transformed_row["course_id"],
            transformed_row["course_date"],
            transformed_row["amount"],
            transformed_row["subsidy"],
            transformed_row["credits_used"],
            source_file,
        ),
    )

def ingest_csv(
    csv_path: str | Path = DEFAULT_CSV_PATH,
    database_path: str | Path = DEFAULT_DATABASE_PATH,
) -> dict[str, int]:
    csv_path = Path(csv_path)
    database_path = Path(database_path)

    if not csv_path.exists():
        raise FileNotFoundError(
            f"Input CSV does not exist: {csv_path}"
        )

    connection = connect_database(database_path)

    try:
        initialise_database(connection)
        source_file = csv_path.name

        valid_count = 0
        rejected_count = 0
        bronze_count = 0

        with csv_path.open(
            mode="r",
            newline="",
            encoding="utf-8",
        ) as source:
            reader = csv.DictReader(source)

            if reader.fieldnames is None:
                raise ValueError("CSV file has no header")

            for raw_row in reader:
                bronze_count += 1

                insert_bronze_row(
                    connection,
                    raw_row,
                    source_file,
                )

                try:
                    transformed_row = validate_and_transform_row(
                        raw_row
                    )

                    insert_silver_row(
                        connection,
                        transformed_row,
                        source_file,
                    )

                    valid_count += 1

                except (TypeError, ValueError, KeyError) as error:
                    insert_rejected_row(
                        connection,
                        raw_row,
                        str(error),
                        source_file,
                    )

                    rejected_count += 1

        refresh_gold_tables(connection)

        return {
            "bronze_count": bronze_count,
            "valid_count": valid_count,
            "rejected_count": rejected_count,
        }

    finally:
        connection.close()

if __name__ == "__main__":
    summary = ingest_csv()
    print("Ingestion completed:")
    print(f"  Bronze rows:   {summary['bronze_count']}")
    print(f"  Valid rows:    {summary['valid_count']}")
    print(f"  Rejected rows: {summary['rejected_count']}")