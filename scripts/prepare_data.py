"""Validate the raw UCI student records and save a stratified enrollment split."""

from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

import click
import pandas as pd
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


def validate_records(students):
    """Check the full raw dataframe before removing any semester information.

    The caller strips header whitespace and retains blank rows during parsing.
    Return None on success or raise ClickException at the first failed check.
    """
    expected = set(ENROLLMENT_COLUMNS + SEMESTER_COLUMNS + ["Target"])
    missing = sorted(expected - set(students.columns))
    extra = sorted(set(students.columns) - expected)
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


def save_split(train, test, output_dir):
    """Write both dataframes to output_dir, restoring the old split on a write error.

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
            enrollment, test_size=0.20, random_state=seed, stratify=enrollment["Target"]
        )
        save_split(train, test, output_dir)
    except (OSError, ValueError) as error:
        raise click.ClickException(str(error)) from error

    click.echo(
        f"Saved {len(train):,} training and {len(test):,} test rows to {output_dir}."
    )


if __name__ == "__main__":
    main()
