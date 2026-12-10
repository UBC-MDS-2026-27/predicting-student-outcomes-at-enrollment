"""Check that enrollment splits preserve row assignments and outcome coverage."""

import pandas as pd
import pytest
from sklearn.model_selection import train_test_split

from src.split_enrollment import split_enrollment


def enrollment_records(dropout, enrolled, graduate):
    """Build a small enrollment table with identifiable rows."""
    outcomes = ["Dropout"] * dropout + ["Enrolled"] * enrolled + ["Graduate"] * graduate
    return pd.DataFrame({"Admission grade": range(len(outcomes)), "Target": outcomes})


def test_preserves_existing_split_and_column_order():
    records = enrollment_records(10, 10, 10)
    expected_train, expected_test = train_test_split(
        records, test_size=0.20, random_state=522, stratify=records["Target"]
    )

    train, test = split_enrollment(records)

    pd.testing.assert_frame_equal(train, expected_train)
    pd.testing.assert_frame_equal(test, expected_test)


def test_unequal_class_sizes_remain_stratified():
    records = enrollment_records(20, 10, 30)
    train, test = split_enrollment(records, seed=17)

    assert len(train) == 48
    assert len(test) == 12
    assert test["Target"].value_counts().to_dict() == {
        "Dropout": 4,
        "Enrolled": 2,
        "Graduate": 6,
    }
    assert train.index.intersection(test.index).empty
    pd.testing.assert_frame_equal(pd.concat([train, test]).sort_index(), records)
    pd.testing.assert_frame_equal(test, split_enrollment(records, seed=17)[1])


def test_smallest_split_with_one_test_record_per_outcome():
    # Eleven rows are the first input size that rounds up to three test rows.
    train, test = split_enrollment(enrollment_records(4, 4, 3))

    assert len(train) == 8
    assert set(train["Target"]) == {"Dropout", "Enrolled", "Graduate"}
    assert test["Target"].value_counts().to_dict() == {
        "Dropout": 1,
        "Enrolled": 1,
        "Graduate": 1,
    }


def test_rejects_outcome_with_only_one_record():
    with pytest.raises(ValueError, match="Each outcome needs at least two records"):
        split_enrollment(enrollment_records(10, 1, 10))


def test_rejects_split_that_drops_an_outcome():
    with pytest.raises(ValueError, match="every outcome in both sets"):
        split_enrollment(enrollment_records(100, 2, 2))
