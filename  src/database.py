from __future__ import annotations
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = PROJECT_ROOT / "sql" / "schema.sql"


def connect_database(database_path: str | Path) -> sqlite3.Connection:
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialise_database(connection: sqlite3.Connection) -> None:
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    connection.executescript(schema_sql)


def refresh_gold_tables(connection: sqlite3.Connection) -> None:
    connection.execute(
        "DELETE FROM gold_participant_course_summary"
    )

    connection.execute(
        """
        INSERT INTO gold_participant_course_summary (
            participant_id,
            participant_name,
            enrolment_count,
            total_course_amount,
            total_subsidy,
            total_credits_used,
            first_course_date,
            latest_course_date
        )
        SELECT
            participant_id,
            participant_name,
            COUNT(*) AS enrolment_count,
            SUM(amount) AS total_course_amount,
            SUM(subsidy) AS total_subsidy,
            SUM(credits_used) AS total_credits_used,
            MIN(course_date) AS first_course_date,
            MAX(course_date) AS latest_course_date
        FROM enrolments
        GROUP BY
            participant_id,
            participant_name
        """
    )

    connection.execute(
        "DELETE FROM gold_course_summary"
    )

    connection.execute(
        """
        INSERT INTO gold_course_summary (
            course_id,
            enrolment_count,
            unique_participant_count,
            total_amount,
            total_subsidy,
            total_credits_used,
            first_enrolment_date,
            latest_enrolment_date
        )
        SELECT
            course_id,
            COUNT(*) AS enrolment_count,
            COUNT(DISTINCT participant_id)
                AS unique_participant_count,
            SUM(amount) AS total_amount,
            SUM(subsidy) AS total_subsidy,
            SUM(credits_used) AS total_credits_used,
            MIN(course_date) AS first_enrolment_date,
            MAX(course_date) AS latest_enrolment_date
        FROM enrolments
        GROUP BY course_id
        """
    )

    connection.commit()