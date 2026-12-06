"""Validate the raw UCI student records and save a stratified enrollment split."""

from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

import click
import pandas as pd
import pandera.pandas as pa
from sklearn.model_selection import train_test_split

# Keep the source spelling of Nacionality and the published CSV column order.
ENROLLMENT_COLUMNS = [
    "Marital status",
    "Application mode",
    "Application order",
    "Course",
    "Daytime/evening attendance",
    "Previous qualification",
    "Previous qualification (grade)",
    "Nacionality",
    "Mother's qualification",
    "Father's qualification",
    "Mother's occupation",
    "Father's occupation",
    "Admission grade",
    "Displaced",
    "Educational special needs",
    "Debtor",
    "Tuition fees up to date",
    "Gender",
    "Scholarship holder",
    "Age at enrollment",
    "International",
    "Unemployment rate",
    "Inflation rate",
    "GDP",
]

SEMESTER_COLUMNS = [
    f"Curricular units {semester} sem ({measure})"
    for semester in ("1st", "2nd")
    for measure in (
        "credited",
        "enrolled",
        "evaluations",
        "approved",
        "grade",
        "without evaluations",
    )
]

DECIMAL_COLUMNS = {
    "Previous qualification (grade)",
    "Admission grade",
    "Unemployment rate",
    "Inflation rate",
    "GDP",
    "Curricular units 1st sem (grade)",
    "Curricular units 2nd sem (grade)",
}

BINARY_COLUMNS = [
    "Daytime/evening attendance",
    "Displaced",
    "Educational special needs",
    "Debtor",
    "Tuition fees up to date",
    "Gender",
    "Scholarship holder",
    "International",
]

# Category codes from the UCI data dictionary:
# https://archive.ics.uci.edu/api/dataset?id=697
# Documented unknown/blank codes remain valid categories.
CATEGORY_VALUES = {
    **{name: [0, 1] for name in BINARY_COLUMNS},
    "Marital status": [1, 2, 3, 4, 5, 6],
    "Application mode": [
        1,
        2,
        5,
        7,
        10,
        15,
        16,
        17,
        18,
        26,
        27,
        39,
        42,
        43,
        44,
        51,
        53,
        57,
    ],
    "Course": [
        33,
        171,
        8014,
        9003,
        9070,
        9085,
        9119,
        9130,
        9147,
        9238,
        9254,
        9500,
        9556,
        9670,
        9773,
        9853,
        9991,
    ],
    "Previous qualification": [
        1,
        2,
        3,
        4,
        5,
        6,
        9,
        10,
        12,
        14,
        15,
        19,
        38,
        39,
        40,
        42,
        43,
    ],
    "Nacionality": [
        1,
        2,
        6,
        11,
        13,
        14,
        17,
        21,
        22,
        24,
        25,
        26,
        32,
        41,
        62,
        100,
        101,
        103,
        105,
        108,
        109,
    ],
    "Mother's qualification": [
        1,
        2,
        3,
        4,
        5,
        6,
        9,
        10,
        11,
        12,
        14,
        18,
        19,
        22,
        26,
        27,
        29,
        30,
        34,
        35,
        36,
        37,
        38,
        39,
        40,
        41,
        42,
        43,
        44,
    ],
    "Father's qualification": [
        1,
        2,
        3,
        4,
        5,
        6,
        9,
        10,
        11,
        12,
        13,
        14,
        18,
        19,
        20,
        22,
        25,
        26,
        27,
        29,
        30,
        31,
        33,
        34,
        35,
        36,
        37,
        38,
        39,
        40,
        41,
        42,
        43,
        44,
    ],
    "Mother's occupation": [
        0,
        1,
        2,
        3,
        4,
        5,
        6,
        7,
        8,
        9,
        10,
        90,
        99,
        122,
        123,
        125,
        131,
        132,
        134,
        141,
        143,
        144,
        151,
        152,
        153,
        171,
        173,
        175,
        191,
        192,
        193,
        194,
    ],
    "Father's occupation": [
        0,
        1,
        2,
        3,
        4,
        5,
        6,
        7,
        8,
        9,
        10,
        90,
        99,
        101,
        102,
        103,
        112,
        114,
        121,
        122,
        123,
        124,
        131,
        132,
        134,
        135,
        141,
        143,
        144,
        151,
        152,
        153,
        154,
        161,
        163,
        171,
        172,
        174,
        175,
        181,
        182,
        183,
        192,
        193,
        194,
        195,
    ],
    "Target": ["Dropout", "Enrolled", "Graduate"],
}

# Inclusive bounds.
# Application order and grade bounds follow the UCI documentation.
# Unemployment is a percentage.
# Age, inflation and GDP bounds are proposed project plausibility rules,
# not UCI-defined limits or bounds estimated from the train/test data.
# These project-specific bounds should be reviewed by the team.
NUMERIC_RANGES = {
    "Application order": (0, 9),
    "Previous qualification (grade)": (0, 200),
    "Admission grade": (0, 200),
    "Age at enrollment": (14, 100),
    "Unemployment rate": (0, 100),
    "Inflation rate": (-20, 30),
    "GDP": (-20, 20),
}

# Validate semester fields before removing them from the modeling data.
SEMESTER_COUNT_COLUMNS = [
    name for name in SEMESTER_COLUMNS if not name.endswith("(grade)")
]

SEMESTER_GRADE_COLUMNS = [
    name for name in SEMESTER_COLUMNS if name.endswith("(grade)")
]

VALIDATION_COLUMNS = {
    name: pa.Column(
        checks=pa.Check.isin(allowed),
        nullable=False,
    )
    for name, allowed in CATEGORY_VALUES.items()
}

VALIDATION_COLUMNS.update(
    {
        name: pa.Column(
            checks=pa.Check.in_range(lower, upper),
            nullable=False,
        )
        for name, (lower, upper) in NUMERIC_RANGES.items()
    }
)

VALIDATION_COLUMNS.update(
    {
        name: pa.Column(
            checks=pa.Check.ge(0),
            nullable=False,
        )
        for name in SEMESTER_COUNT_COLUMNS
    }
)

VALIDATION_COLUMNS.update(
    {
        name: pa.Column(
            checks=pa.Check.in_range(0, 20),
            nullable=False,
        )
        for name in SEMESTER_GRADE_COLUMNS
    }
)

EXPECTED_COLUMNS = set(ENROLLMENT_COLUMNS + SEMESTER_COLUMNS + ["Target"])

if set(VALIDATION_COLUMNS) != EXPECTED_COLUMNS:
    raise RuntimeError("Validation rules must cover every expected raw column.")

# validate_records() also checks numeric types, finite values and whole numbers.
CATEGORY_SCHEMA = pa.DataFrameSchema(
    VALIDATION_COLUMNS,
    strict=True,
)


def validate_records(students):
    """Validate raw records before removing semester information.

    The caller strips header whitespace and retains blank rows during parsing.
    Return None on success or raise ClickException when a check fails.
    """
    missing = sorted(EXPECTED_COLUMNS - set(students.columns))
    extra = sorted(set(students.columns) - EXPECTED_COLUMNS)

    if missing or extra or not students.columns.is_unique:
        raise click.ClickException(
            f"Expected unique UCI columns. Missing {missing}, unexpected {extra}."
        )

    if not isinstance(students.index, pd.RangeIndex):
        raise click.ClickException("A record has more fields than the CSV header.")

    if students.empty:
        raise click.ClickException("The CSV contains no student records.")

    # The published source is complete, so every field must have a value.
    blank = students.replace(r"^\s*$", pd.NA, regex=True).isna()
    empty_rows = blank.all(axis=1)

    if empty_rows.any():
        raise click.ClickException(f"Found {empty_rows.sum()} empty student records.")

    incomplete = students.columns[blank.any()].tolist()
    if incomplete:
        raise click.ClickException(f"Missing values in {', '.join(incomplete)}.")

    for name in ENROLLMENT_COLUMNS + SEMESTER_COLUMNS:
        values = students[name]

        if values.dtype.kind not in "iuf" or values.abs().eq(float("inf")).any():
            raise click.ClickException(f"{name} must contain finite numbers.")

        if name not in DECIMAL_COLUMNS and (values % 1 != 0).any():
            raise click.ClickException(f"{name} must contain whole numbers.")

    if set(students["Target"]) != {"Dropout", "Enrolled", "Graduate"}:
        raise click.ClickException(
            "Target must contain Dropout, Enrolled and Graduate."
        )

    # Different students can look identical once semester fields are removed.
    duplicates = students.duplicated().sum()
    if duplicates:
        raise click.ClickException(f"Found {duplicates} duplicate raw records.")

    # Stop before splitting or saving if a category or numeric range is invalid.
    try:
        CATEGORY_SCHEMA.validate(students, lazy=True)
    except pa.errors.SchemaErrors as error:
        raise click.ClickException(
            "Invalid category codes or numeric ranges:\n"
            f"{error.failure_cases.to_string(index=False)}"
        ) from error

    # Valid codes can still hide a column accidentally replaced by one value.
    # Check the full raw dataset before splitting, not small subsets.
    constant_columns = [
        name
        for name in CATEGORY_VALUES
        if students[name].nunique(dropna=False) < 2
    ]

    if constant_columns:
        raise click.ClickException(
            "Categorical columns must contain at least two distinct values. "
            "Single-value columns: "
            + ", ".join(constant_columns)
        )


def save_split(train, test, output_dir):
    """Write both dataframes, restoring the old split on a write error.

    Return None. Stage both files on the destination filesystem before replacing
    either CSV so a failed export does not leave a partially written file.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    train_path = output_dir / "train.csv"
    test_path = output_dir / "test.csv"

    with TemporaryDirectory(dir=output_dir) as temp:
        staging = Path(temp)
        train.to_csv(staging / "train.csv", index=False, lineterminator="\n")
        test.to_csv(staging / "test.csv", index=False, lineterminator="\n")

        backup = staging / "previous_train.csv"
        if train_path.exists():
            copyfile(train_path, backup)

        (staging / "train.csv").replace(train_path)

        try:
            (staging / "test.csv").replace(test_path)
        except OSError:
            if backup.exists():
                backup.replace(train_path)
            else:
                train_path.unlink()
            raise


@click.command()
@click.option(
    "--input",
    "input_path",
    required=True,
    type=click.Path(exists=True, dir_okay=False, readable=True, path_type=Path),
    help="Semicolon-delimited CSV produced by download_data.py.",
)
@click.option(
    "--output-dir",
    required=True,
    type=click.Path(file_okay=False, path_type=Path),
    help="Directory for train.csv and test.csv. Existing splits are replaced.",
)
@click.option(
    "--seed",
    default=522,
    show_default=True,
    type=click.IntRange(0, 2**32 - 1),
    help="Random seed for the stratified 80/20 split.",
)
def main(input_path, output_dir, seed):
    """Check raw records and save enrollment predictors and Target for each split."""
    for filename in ("train.csv", "test.csv"):
        if input_path.resolve() == (output_dir / filename).resolve():
            raise click.ClickException("The output must not overwrite the raw input.")

    try:
        students = pd.read_csv(input_path, sep=";", skip_blank_lines=False)
        students.columns = students.columns.str.strip()

        validate_records(students)

        enrollment = students[ENROLLMENT_COLUMNS + ["Target"]]
        train, test = train_test_split(
            enrollment,
            test_size=0.20,
            random_state=seed,
            stratify=enrollment["Target"],
        )

        save_split(train, test, output_dir)

    except (OSError, ValueError) as error:
        raise click.ClickException(str(error)) from error

    click.echo(
        f"Saved {len(train):,} training and {len(test):,} test rows to {output_dir}."
    )


if __name__ == "__main__":
    main()