from __future__ import annotations
from datetime import datetime
from typing import Any

SUPPORTED_DATE_FORMATS = (
    "%d/%m/%Y",
    "%m/%d/%Y",
    "%d-%b-%y",
    "%d-%b-%Y",
    "%Y-%m-%d",
)

CANONICAL_PARTICIPANT_NAMES = {
    "P001": "Alice Tan",
    "P002": "Bob Lee",
    "P003": "Charlie Ng",
    "P004": "Diana Lim",
    "P005": "Edward Goh",
    "P006": "Fiona Wong",
    "P007": "Grace Koh",
    "P008": "Henry Teo",
    "P009": "Irene Chua",
}

def parse_course_date(
    value: str,
    minimum_year: int = 2000,
) -> str:
    if value is None or not str(value).strip():
        raise ValueError("course_date is empty")

    raw_value = str(value).strip()

    for date_format in SUPPORTED_DATE_FORMATS:
        try:
            parsed_date = datetime.strptime(raw_value, date_format)

            if parsed_date.year < minimum_year:
                raise ValueError(
                    f"course_date is suspiciously old: {raw_value}"
                )

            return parsed_date.strftime("%Y-%m-%d")

        except ValueError as error:
            if "suspiciously old" in str(error):
                raise

    raise ValueError(f"invalid course_date: {raw_value}")

def parse_non_negative_float(
    value: Any,
    field_name: str,
) -> float:
    try:
        parsed_value = float(value)
    except (TypeError, ValueError) as error:
        raise ValueError(
            f"{field_name} is not numeric: {value}"
        ) from error

    if parsed_value < 0:
        raise ValueError(
            f"{field_name} cannot be negative: {parsed_value}"
        )

    return parsed_value

def canonical_participant_name(
    participant_id: str,
    source_name: str,
) -> str:
    participant_id = participant_id.strip()

    if participant_id in CANONICAL_PARTICIPANT_NAMES:
        return CANONICAL_PARTICIPANT_NAMES[participant_id]

    if source_name is None or not str(source_name).strip():
        raise ValueError(
            f"participant_name is missing for {participant_id}"
        )

    return str(source_name).strip()

def validate_and_transform_row(row: dict[str, Any]) -> dict[str, Any]:
    required_fields = {
        "enrollment_id",
        "participant_id",
        "participant_name",
        "course_id",
        "course_date",
        "amount",
        "subsidy",
        "credits_used",
    }

    missing_fields = required_fields.difference(row.keys())

    if missing_fields:
        raise ValueError(
            f"missing required fields: {sorted(missing_fields)}"
        )

    enrollment_id = int(row["enrollment_id"])
    course_id = int(row["course_id"])

    if enrollment_id <= 0:
        raise ValueError("enrollment_id must be positive")

    if course_id <= 0:
        raise ValueError("course_id must be positive")

    participant_id = str(row["participant_id"]).strip()

    if not participant_id:
        raise ValueError("participant_id is empty")

    amount = parse_non_negative_float(
        row["amount"],
        "amount",
    )

    subsidy = parse_non_negative_float(
        row["subsidy"],
        "subsidy",
    )

    credits_used = parse_non_negative_float(
        row["credits_used"],
        "credits_used",
    )

    if subsidy > amount:
        raise ValueError(
            "subsidy cannot be greater than amount"
        )

    expected_credits = round(amount - subsidy, 2)

    if round(credits_used, 2) != expected_credits:
        raise ValueError(
            "credits_used must equal amount minus subsidy"
        )

    return {
        "enrollment_id": enrollment_id,
        "participant_id": participant_id,
        "participant_name": canonical_participant_name(
            participant_id,
            row["participant_name"],
        ),
        "course_id": course_id,
        "course_date": parse_course_date(row["course_date"]),
        "amount": amount,
        "subsidy": subsidy,
        "credits_used": credits_used,
    }