"""Regression tests for the six EDA sections using small offline fixtures.

Expected CSVs were captured from the original script before extraction.
Each section has two ordinary cases, an edge case and an invalid-input case.
"""

import importlib
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import pytest
from PIL import Image


FIXTURES = Path(__file__).parent / "fixtures" / "eda"
SECTIONS = [
    ("profile", "Target", ["eda_training_profile.csv"]),
    ("outcomes", "Target", ["eda_outcome_summary.csv", "eda_outcomes.png"]),
    (
        "entry",
        "Age at enrollment",
        [
            "eda_entry_summary.csv",
            "eda_entry_distribution.csv",
            "eda_entry_intervals.png",
            "eda_entry_boxplots.png",
        ],
    ),
    ("routes", "Application mode", ["eda_application_routes.csv", "eda_application_routes.png"]),
    ("programs", "Course", ["eda_program_summary.csv", "eda_programs.png"]),
    ("financial", "Debtor", ["eda_financial_summary.csv"]),
]


@pytest.fixture(autouse=True)
def close_figures():
    """Clean up figures even when an invalid-input test raises."""
    yield
    plt.close("all")


@pytest.mark.parametrize("section,missing_column,filenames", SECTIONS)
@pytest.mark.parametrize("case", ["balanced", "unequal", "edge"])
def test_section_preserves_outputs(section, missing_column, filenames, case, tmp_path):
    """Tables match the original analysis and every promised PNG is readable."""
    module = importlib.import_module(f"src.eda_{section}")
    function = getattr(module, f"write_{section}")
    data = pd.read_csv(FIXTURES / f"{case}.csv")
    original = data.copy(deep=True)

    result = function(data, tmp_path)

    assert result is None
    pd.testing.assert_frame_equal(data, original)
    assert sorted(p.name for p in tmp_path.iterdir()) == sorted(filenames)
    for filename in filenames:
        path = tmp_path / filename
        if filename == "eda_entry_distribution.csv":
            stats = pd.read_csv(path).set_index(["Population", "Measure"])
            for (population, measure), row in stats.iterrows():
                group = data
                if population != "All students":
                    group = data.loc[data["Target"] == population]
                assert row["count"] == len(group)
                assert row["mean"] == pytest.approx(group[measure].mean())
                for column, q in [("25%", 0.25), ("50%", 0.5), ("75%", 0.75)]:
                    assert row[column] == pytest.approx(group[measure].quantile(q))
            assert set(stats.index.get_level_values("Population")) == {
                "All students",
                *data["Target"],
            }
        elif path.suffix == ".csv":
            pd.testing.assert_frame_equal(
                pd.read_csv(path),
                pd.read_csv(FIXTURES / case / filename),
                check_exact=False,
                rtol=1e-12,
                atol=1e-12,
            )
        else:
            with Image.open(path) as image:
                assert image.format == "PNG"
                assert image.width > 100 and image.height > 100
                image.verify()


@pytest.mark.parametrize("section,missing_column,filenames", SECTIONS)
def test_section_rejects_missing_column(section, missing_column, filenames, tmp_path):
    """Missing required data fails rather than producing an incorrect summary."""
    module = importlib.import_module(f"src.eda_{section}")
    function = getattr(module, f"write_{section}")
    data = pd.read_csv(FIXTURES / "balanced.csv").drop(columns=missing_column)

    with pytest.raises(KeyError, match=missing_column):
        function(data, tmp_path)
