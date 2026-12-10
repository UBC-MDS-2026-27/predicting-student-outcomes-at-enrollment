"""Generate the financial-status summary."""

import click
import pandas as pd

from src.eda_constants import CLASSES


def write_financial(eda, output_dir):
    """Write the financial-status summary.

    Parameters
    ----------
    eda : pandas.DataFrame
        Validated training records. Required columns: Target, Tuition fees up to date, Debtor, Scholarship holder.
    output_dir : pathlib.Path
        Existing directory in which to save this section's CSVs and figures.

    Returns
    -------
    None
        Writes the original EDA output filenames into output_dir.

    Raises
    ------
    KeyError
        If a required column is missing.
    OSError
        If the output files cannot be written.
    """
    financial_tables = []

    for column, status_labels in [
        (
            "Tuition fees up to date",
            {0: "Fees outstanding", 1: "Fees current"},
        ),
        (
            "Debtor",
            {0: "No recorded debt", 1: "Recorded debt"},
        ),
        (
            "Scholarship holder",
            {0: "No scholarship", 1: "Scholarship holder"},
        ),
    ]:
        counts = pd.crosstab(eda[column], eda["Target"]).reindex(
            index=[0, 1], columns=CLASSES, fill_value=0
        )

        totals = counts.sum(axis=1)
        percentages = counts.div(totals.replace(0, float("nan")), axis=0) * 100

        table = percentages.rename(
            columns={
                "Dropout": "Dropped out (%)",
                "Enrolled": "Still enrolled (%)",
                "Graduate": "Graduated (%)",
            }
        )
        table.insert(0, "Students", totals)
        table.insert(
            0, "Recorded status", [status_labels[value] for value in table.index]
        )
        table.insert(0, "Variable", column)
        financial_tables.append(table)

    financial = pd.concat(financial_tables, ignore_index=True)
    financial.to_csv(
        output_dir / "eda_financial_summary.csv",
        index=False,
    )
    click.echo("Saved financial-status summary.")
