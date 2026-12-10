"""Generate the outcome summary and bar chart."""

import click
import matplotlib.pyplot as plt

from src.summarize_outcomes import summarize_outcomes


def write_outcomes(eda, output_dir):
    """Write the outcome summary and bar chart.

    Parameters
    ----------
    eda : pandas.DataFrame
        Validated training records. Required columns: Target.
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
    ValueError
        If target labels are empty, missing or unknown.
    OSError
        If the output files cannot be written.
    """
    outcome_summary = summarize_outcomes(eda["Target"])

    output_path = output_dir / "eda_outcome_summary.csv"
    outcome_summary.to_csv(output_path, index=False)
    click.echo(f"Saved {output_path}.")

    fig, ax = plt.subplots(figsize=(8.2, 2.8), layout="constrained")

    ax.barh(
        outcome_summary["Outcome"],
        outcome_summary["Percentage"],
        color=["#325563", "#8495AA", "#538578"],
        height=0.58,
    )

    for position, row in enumerate(outcome_summary.itertuples(index=False)):
        ax.text(
            row.Percentage + 1,
            position,
            f"{row.Percentage:.1f}% ({row.Students:,})",
            va="center",
        )

    ax.invert_yaxis()
    ax.set_xlim(0, 65)
    ax.set_xlabel("Percentage of training students")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)

    figure_path = output_dir / "eda_outcomes.png"
    fig.savefig(figure_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    click.echo(f"Saved {figure_path}.")
