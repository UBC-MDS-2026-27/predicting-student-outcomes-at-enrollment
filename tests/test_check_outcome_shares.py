import pandas as pd
import pytest

from src.check_outcome_shares import check_outcome_shares


@pytest.mark.parametrize(
    ("labels", "expected"),
    [
        pytest.param(["Dropout", "Enrolled", "Graduate"] * 4, True, id="balanced"),
        pytest.param(
            ["Dropout"] * 2 + ["Enrolled"] * 3 + ["Graduate"] * 5,
            True,
            id="unequal-valid",
        ),
        pytest.param(
            ["Dropout"] + ["Enrolled"] * 3 + ["Graduate"] * 6,
            True,
            id="exactly-10-percent",
        ),
        pytest.param(
            ["Dropout"] + ["Enrolled"] * 4 + ["Graduate"] * 6,
            False,
            id="below-10-percent",
        ),
        pytest.param(["Dropout", "Enrolled", "Gradute"] * 4, False, id="typo"),
        pytest.param(["Dropout", "Graduate"] * 4, False, id="absent-class"),
        pytest.param(["Dropout", "Enrolled", "Graduate", None], False, id="null"),
        pytest.param([], False, id="empty"),
    ],
)
def test_target_shares(labels, expected):
    assert check_outcome_shares(pd.DataFrame({"Target": labels})) is expected


def test_missing_target_column():
    with pytest.raises(KeyError, match="Target"):
        check_outcome_shares(pd.DataFrame({"Outcome": ["Graduate"]}))
