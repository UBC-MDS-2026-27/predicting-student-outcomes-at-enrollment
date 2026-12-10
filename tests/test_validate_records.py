"""Test the raw student-record validation used before splitting the data."""

import click
import pandas as pd
import pytest

from scripts.prepare_data import validate_records


@pytest.fixture
def valid_records():
    """Return three synthetic records with all expected fields and outcomes."""
    records = {
        "Marital status": [1, 2, 1],
        "Application mode": [1, 2, 5],
        "Application order": [1, 2, 1],
        "Course": [33, 171, 8014],
        "Daytime/evening attendance": [0, 1, 1],
        "Previous qualification": [1, 2, 3],
        "Previous qualification (grade)": [130.0, 145.5, 150.0],
        "Nacionality": [1, 2, 1],
        "Mother's qualification": [1, 2, 3],
        "Father's qualification": [1, 2, 3],
        "Mother's occupation": [0, 1, 2],
        "Father's occupation": [0, 1, 2],
        "Admission grade": [125.0, 140.5, 155.0],
        "Displaced": [0, 1, 0],
        "Educational special needs": [1, 0, 0],
        "Debtor": [1, 0, 0],
        "Tuition fees up to date": [0, 1, 1],
        "Gender": [1, 0, 1],
        "Scholarship holder": [0, 0, 1],
        "Age at enrollment": [19, 24, 20],
        "International": [0, 1, 0],
        "Unemployment rate": [8.0, 9.5, 8.0],
        "Inflation rate": [1.5, 1.2, 1.5],
        "GDP": [0.8, -0.5, 0.8],
    }
    for semester in ("1st", "2nd"):
        prefix = f"Curricular units {semester} sem"
        records[f"{prefix} (credited)"] = [0, 0, 0]
        records[f"{prefix} (enrolled)"] = [6, 6, 6]
        records[f"{prefix} (evaluations)"] = [5, 6, 6]
        records[f"{prefix} (approved)"] = [2, 4, 6]
        records[f"{prefix} (grade)"] = [10.0, 12.5, 15.0]
        records[f"{prefix} (without evaluations)"] = [1, 0, 0]

    records["Target"] = ["Dropout", "Enrolled", "Graduate"]
    return pd.DataFrame(records)


def test_accepts_valid_raw_records(valid_records):
    assert validate_records(valid_records) is None


def test_accepts_records_that_only_differ_in_semester_data(valid_records):
    similar_record = valid_records.iloc[[0]].copy()
    similar_record.loc[0, "Curricular units 1st sem (grade)"] = 11.0
    records = pd.concat([valid_records, similar_record], ignore_index=True)

    assert validate_records(records) is None


def test_rejects_invalid_category_code(valid_records):
    valid_records.loc[1, "Course"] = 123456

    with pytest.raises(click.ClickException, match="Invalid category codes") as error:
        validate_records(valid_records)

    assert "Course" in error.value.message
    assert "123456" in error.value.message


def test_rejects_invalid_outcome_label(valid_records):
    valid_records.loc[2, "Target"] = "Gradute"

    with pytest.raises(
        click.ClickException, match="Target must contain Dropout, Enrolled and Graduate"
    ):
        validate_records(valid_records)


def test_rejects_duplicate_raw_record(valid_records):
    duplicates = pd.concat([valid_records, valid_records.iloc[[0]]], ignore_index=True)

    with pytest.raises(click.ClickException, match=r"Found 1 duplicate raw records\."):
        validate_records(duplicates)
