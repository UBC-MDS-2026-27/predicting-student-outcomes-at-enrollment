"""Create EDA figures and tables from the training split."""

from pathlib import Path

import click
import matplotlib.pyplot as plt
import pandas as pd


@click.command()
@click.option(
    "--input",
    "input_path",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Path to the training CSV.",
)
@click.option(
    "--output-dir",
    required=True,
    type=click.Path(file_okay=False, path_type=Path),
    help="Directory for EDA figures and tables.",
)
def main(input_path, output_dir):
    """Read training data and generate exploratory outputs."""
    eda = pd.read_csv(input_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    click.echo(f"Loaded {len(eda):,} training rows.")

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

    classes = ["Dropout", "Enrolled", "Graduate"]
    counts = eda["Target"].value_counts().reindex(classes)

    outcome_summary = pd.DataFrame(
        {
            "Outcome": classes,
            "Students": counts.to_numpy(),
            "Percentage": (100 * counts / counts.sum()).to_numpy(),
        }
    )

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

    entry_summary = (
        eda.groupby("Target")[["Age at enrollment", "Admission grade"]]
        .agg(["count", "median", "min", "max"])
        .reindex(classes)
    )

    entry_summary.columns = [
        f"{measure}_{stat}" for measure, stat in entry_summary.columns
    ]

    entry_summary.to_csv(output_dir / "eda_entry_summary.csv")
    click.echo("Saved entry summary.")

    colors = ["#325563", "#8495AA", "#538578"]
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.0), layout="constrained")

    for ax, measure, label in zip(
        axes,
        ["Age at enrollment", "Admission grade"],
        ["Age at enrollment (years)", "Admission grade (points out of 200)"],
    ):
        stats = (
            eda.groupby("Target")[measure]
            .quantile([0.25, 0.5, 0.75])
            .unstack()
            .reindex(classes)
        )

        for position, outcome in enumerate(classes):
            row = stats.loc[outcome]
            ax.plot(
                [row[0.25], row[0.75]],
                [position, position],
                linewidth=7,
                color=colors[position],
                alpha=0.6,
                solid_capstyle="round",
            )
            ax.scatter(
                row[0.5],
                position,
                color=colors[position],
                s=65,
                edgecolor="white",
                zorder=3,
            )

        ax.set_yticks(range(len(classes)), classes)
        ax.set_ylim(2.5, -0.5)
        ax.set_xlabel(label)
        ax.grid(axis="x", alpha=0.2)
        ax.spines[["top", "right", "left"]].set_visible(False)

    fig.suptitle(
        "Dot = median; line = middle 50% (25th–75th percentiles)",
        fontsize=10,
    )

    fig.savefig(
        output_dir / "eda_entry_intervals.png",
        dpi=300,
        bbox_inches="tight",
    )
    plt.close(fig)
    click.echo("Saved entry interval figure.")

    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.5), layout="constrained")

    for ax, measure, label in zip(
        axes,
        ["Age at enrollment", "Admission grade"],
        ["Age at enrollment (years)", "Admission grade (points out of 200)"],
    ):
        groups = [eda.loc[eda["Target"] == outcome, measure] for outcome in classes]

        boxes = ax.boxplot(
            groups,
            orientation="horizontal",
            tick_labels=classes,
            patch_artist=True,
            medianprops={"color": "black"},
            flierprops={"marker": "o", "markersize": 3, "alpha": 0.4},
        )

        for box, color in zip(boxes["boxes"], colors):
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
    ).reindex(columns=classes, fill_value=0)

    program_totals = program_counts.sum(axis=1)
    programs = program_counts.div(program_totals, axis=0) * 100
    programs.insert(0, "Students", program_totals)
    programs = programs.sort_values("Students", ascending=False)
    programs.index.name = "Program"

    programs.to_csv(output_dir / "eda_program_summary.csv")
    click.echo("Saved program summary.")

    from textwrap import fill

    fig, ax = plt.subplots(figsize=(10, 10), layout="constrained")

    labels = [
        f"{fill(program, width=25)}\n(n={int(students):,})"
        for program, students in programs["Students"].items()
    ]
    left = pd.Series(0.0, index=programs.index)

    for outcome, color in zip(classes, colors):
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
            index=[0, 1], columns=classes, fill_value=0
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


if __name__ == "__main__":
    main()
