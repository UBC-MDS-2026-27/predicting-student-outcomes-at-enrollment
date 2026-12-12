"""Generate the entry statistics and boxplots."""

import click
import pandas as pd
import matplotlib.pyplot as plt

from src.eda_constants import CLASSES, COLORS


def write_entry(eda, output_dir):
    """Write the entry statistics and boxplots.

    Parameters
    ----------
    eda : pandas.DataFrame
        Validated training records. Required columns: Target, Age at enrollment, Admission grade.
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
    entry_summary = (
        eda.groupby("Target")[["Age at enrollment", "Admission grade"]]
        .agg(["count", "median", "min", "max"])
        .reindex(CLASSES)
    )

    entry_summary.columns = [
        f"{measure}_{stat}" for measure, stat in entry_summary.columns
    ]

    entry_summary.to_csv(output_dir / "eda_entry_summary.csv")
    click.echo("Saved entry summary.")

    # Export the group quartiles shown in the boxplots and the cohort age summary.
    measures = ["Age at enrollment", "Admission grade"]
    groups = [("All students", eda), *eda.groupby("Target")]
    distributions = {
        name: records[measures].describe().T for name, records in groups
    }
    pd.concat(distributions, names=["Population", "Measure"]).to_csv(
        output_dir / "eda_entry_distribution.csv"
    )

    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.5), layout="constrained")

    for ax, measure, label in zip(
        axes,
        ["Age at enrollment", "Admission grade"],
        ["Age at enrollment (years)", "Admission grade (points out of 200)"],
    ):
        groups = [eda.loc[eda["Target"] == outcome, measure] for outcome in CLASSES]

        boxes = ax.boxplot(
            groups,
            orientation="horizontal",
            tick_labels=CLASSES,
            patch_artist=True,
            medianprops={"color": "black"},
            flierprops={"marker": "o", "markersize": 3, "alpha": 0.4},
        )

        for box, color in zip(boxes["boxes"], COLORS):
            box.set_facecolor(color)
            box.set_alpha(0.65)

        ax.invert_yaxis()
        ax.set_xlabel(label)
        ax.grid(axis="x", alpha=0.2)
        ax.spines[["top", "right", "left"]].set_visible(False)

    fig.suptitle(
        "Box = middle 50%; black line = median\n"
        "Points = observations beyond the whiskers",
        fontsize=10,
    )

    fig.savefig(
        output_dir / "eda_entry_boxplots.png",
        dpi=300,
        bbox_inches="tight",
    )
    plt.close(fig)
    click.echo("Saved entry boxplots.")
