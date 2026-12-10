"""Generate the training-data profile."""

import click
import pandas as pd


def write_profile(eda, output_dir):
    """Write the training-data profile.

    Parameters
    ----------
    eda : pandas.DataFrame
        Validated training records. Required columns: Target, Mother's qualification, Father's qualification.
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
    profile = pd.DataFrame(
        {
            "Training-data check": [
                "Student records",
                "Candidate predictors",
                "Empty cells",
                "Exact duplicate rows",
                "Unknown maternal qualification",
                "Unknown paternal qualification",
            ],
            "Count": [
                len(eda),
                eda.drop(columns="Target").shape[1],
                eda.isna().sum().sum(),
                eda.duplicated().sum(),
                eda["Mother's qualification"].eq(34).sum(),
                eda["Father's qualification"].eq(34).sum(),
            ],
        }
    )

    profile.to_csv(
        output_dir / "eda_training_profile.csv",
        index=False,
    )
    click.echo("Saved training-data profile.")
