"""Generate the program summary and stacked bar chart."""

from textwrap import fill

import click
import matplotlib.pyplot as plt
import pandas as pd

from src.eda_constants import CLASSES, COLORS


def write_programs(eda, output_dir):
    """Write the program summary and stacked bar chart.

    Parameters
    ----------
    eda : pandas.DataFrame
        Validated training records. Required columns: Target, Course.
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
    click.ClickException
        If Course contains an unknown program code.
    OSError
        If the output files cannot be written.
    """
    program_names = {
        33: "Biofuel Production Technologies",
        171: "Animation and Multimedia Design",
        8014: "Social Service (evening)",
        9003: "Agronomy",
        9070: "Communication Design",
        9085: "Veterinary Nursing",
        9119: "Informatics Engineering",
        9130: "Equine studies",
        9147: "Management",
        9238: "Social Service",
        9254: "Tourism",
        9500: "Nursing",
        9556: "Oral Hygiene",
        9670: "Advertising and Marketing Management",
        9773: "Journalism and Communication",
        9853: "Basic Education",
        9991: "Management (evening)",
    }

    program_labels = eda["Course"].map(program_names)
    if program_labels.isna().any():
        raise click.ClickException("Found an unknown Course code.")

    program_counts = pd.crosstab(
        program_labels,
        eda["Target"],
    ).reindex(columns=CLASSES, fill_value=0)

    program_totals = program_counts.sum(axis=1)
    programs = program_counts.div(program_totals, axis=0) * 100
    programs.insert(0, "Students", program_totals)
    programs = programs.sort_values("Students", ascending=False)
    programs.index.name = "Program"

    programs.to_csv(output_dir / "eda_program_summary.csv")
    click.echo("Saved program summary.")

    fig, ax = plt.subplots(figsize=(10, 10), layout="constrained")

    labels = [
        f"{fill(program, width=25)}\n(n={int(students):,})"
        for program, students in programs["Students"].items()
    ]
    left = pd.Series(0.0, index=programs.index)

    for outcome, color in zip(CLASSES, COLORS):
        widths = programs[outcome]

        ax.barh(
            labels,
            widths,
            left=left,
            color=color,
            label=outcome,
            height=0.72,
        )

        for position, (start, width) in enumerate(zip(left, widths)):
            if width >= 6:
                ax.text(
                    start + width / 2,
                    position,
                    f"{width:.0f}",
                    ha="center",
                    va="center",
                    color="white",
                    fontsize=9,
                )

        left = left + widths

    ax.set_xlim(0, 100)
    ax.invert_yaxis()
    ax.set_xlabel("Percentage of training students within each program")
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1),
        ncol=3,
        frameon=False,
    )
    ax.tick_params(axis="y", length=0, labelsize=9)
    ax.spines[["top", "right", "left"]].set_visible(False)

    fig.savefig(
        output_dir / "eda_programs.png",
        dpi=300,
        bbox_inches="tight",
    )
    plt.close(fig)
    click.echo("Saved program figure.")
