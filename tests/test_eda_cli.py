"""Check the command-line entry point after extracting its sections."""

from pathlib import Path

from click.testing import CliRunner
import pandas as pd

from scripts.eda import main


FIXTURES = Path(__file__).parent / "fixtures" / "eda"


def test_cli_creates_all_outputs(tmp_path):
    """The original CLI options produce all seven tables and four figures."""
    output = tmp_path / "new-results"
    result = CliRunner().invoke(
        main,
        ["--input", str(FIXTURES / "balanced.csv"), "--output-dir", str(output)],
    )

    assert result.exit_code == 0, result.output
    assert len(list(output.glob("*.csv"))) == 7
    assert len(list(output.glob("*.png"))) == 4
    for expected in (FIXTURES / "balanced").glob("*.csv"):
        pd.testing.assert_frame_equal(
            pd.read_csv(output / expected.name), pd.read_csv(expected)
        )


def test_cli_rejects_missing_input(tmp_path):
    """Missing training data is rejected before an output directory is created."""
    output = tmp_path / "results"
    result = CliRunner().invoke(
        main,
        ["--input", str(tmp_path / "missing.csv"), "--output-dir", str(output)],
    )

    assert result.exit_code != 0
    assert "does not exist" in result.output
    assert not output.exists()
