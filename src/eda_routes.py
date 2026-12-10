"""Generate the application-route summary and bar chart."""

import click
import matplotlib.pyplot as plt
import pandas as pd


def write_routes(eda, output_dir):
    """Write the application-route summary and bar chart.

    Parameters
    ----------
    eda : pandas.DataFrame
        Validated training records. Required columns: Target, Age at enrollment, Application mode.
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
    route_rows = []

    for population, frame in [
        ("All ages", eda),
        ("Age 24 and older", eda.loc[eda["Age at enrollment"] >= 24]),
    ]:
        is_over_23_route = frame["Application mode"].eq(39)

        for route, mask in [
            ("Over-23 route", is_over_23_route),
            ("Other routes", ~is_over_23_route),
        ]:
            outcomes = frame.loc[mask, "Target"]
            students = len(outcomes)
            dropouts = int(outcomes.eq("Dropout").sum())

            route_rows.append(
                {
                    "Population": population,
                    "Route": route,
                    "Students": students,
                    "Dropouts": dropouts,
                    "Dropout percentage": (
                        100 * dropouts / students if students else float("nan")
                    ),
                }
            )

    routes = pd.DataFrame(route_rows)
    routes.to_csv(output_dir / "eda_application_routes.csv", index=False)
    click.echo("Saved application-route summary.")

    fig, ax = plt.subplots(figsize=(8.2, 3.4), layout="constrained")

    for offset, route, color in [
        (-0.18, "Over-23 route", "#325563"),
        (0.18, "Other routes", "#8495AA"),
    ]:
        group = routes.loc[routes["Route"] == route]
        positions = [i + offset for i in range(len(group))]

        ax.barh(
            positions,
            group["Dropout percentage"],
            height=0.30,
            color=color,
            label=route,
        )

        for position, percentage, students in zip(
            positions,
            group["Dropout percentage"],
            group["Students"],
        ):
            ax.text(
                percentage + 0.9,
                position,
                f"{percentage:.1f}% (n={students:,})",
                va="center",
                fontsize=9,
            )

    ax.set_yticks([0, 1], ["All ages", "Age 24 and older"])
    ax.invert_yaxis()
    ax.set_xlim(0, 80)
    ax.set_xlabel("Percentage who dropped out within each group")
    ax.legend(
        loc="lower left",
        bbox_to_anchor=(0, 1),
        frameon=False,
        ncol=2,
    )
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)

    fig.savefig(
        output_dir / "eda_application_routes.png",
        dpi=300,
        bbox_inches="tight",
    )
    plt.close(fig)
    click.echo("Saved application-route figure.")
