"""Create EDA figures and tables from the training split.

Each section lives in a focused src/eda_*.py module. This script handles
command-line arguments, loads the training data and runs those sections.
"""

from pathlib import Path
import sys

import click
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.eda_profile import write_profile
from src.eda_outcomes import write_outcomes
from src.eda_entry import write_entry
from src.eda_routes import write_routes
from src.eda_programs import write_programs
from src.eda_financial import write_financial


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

    write_profile(eda, output_dir)
    write_outcomes(eda, output_dir)
    write_entry(eda, output_dir)
    write_routes(eda, output_dir)
    write_programs(eda, output_dir)
    write_financial(eda, output_dir)


if __name__ == "__main__":
    main()
