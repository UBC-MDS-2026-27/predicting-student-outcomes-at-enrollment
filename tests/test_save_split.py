"""Verify the paired train and test CSV export used by prepare_data.py."""

import pandas as pd
import pytest

from scripts.prepare_data import save_split


def test_writes_both_partitions_without_dataframe_indices(tmp_path):
    train = pd.DataFrame(
        {"Age at enrollment": [18, 20], "Target": ["Graduate", "Enrolled"]},
        index=[7, 3],
    )
    test = pd.DataFrame({"Age at enrollment": [27], "Target": ["Dropout"]}, index=[11])
    output = tmp_path / "nested" / "processed"

    save_split(train, test, output)

    assert (output / "train.csv").read_bytes() == (
        b"Age at enrollment,Target\n18,Graduate\n20,Enrolled\n"
    )
    assert (
        output / "test.csv"
    ).read_bytes() == b"Age at enrollment,Target\n27,Dropout\n"


def test_replaces_both_outputs_if_a_split_already_exists(tmp_path):
    train = pd.DataFrame({"Target": ["Dropout", "Enrolled"]})
    test = pd.DataFrame({"Target": ["Graduate"]})
    for filename in ("train.csv", "test.csv"):
        (tmp_path / filename).write_text("Previous export\n")

    save_split(train, test, tmp_path)

    assert (tmp_path / "train.csv").read_bytes() == b"Target\nDropout\nEnrolled\n"
    assert (tmp_path / "test.csv").read_bytes() == b"Target\nGraduate\n"


def test_single_record_partitions_keep_the_same_csv_schema(tmp_path):
    train = pd.DataFrame({"Target": ["Graduate"]})
    test = pd.DataFrame({"Target": ["Dropout"]})

    save_split(train, test, tmp_path)

    assert (tmp_path / "train.csv").read_bytes() == b"Target\nGraduate\n"
    assert (tmp_path / "test.csv").read_bytes() == b"Target\nDropout\n"


def test_restores_previous_train_csv_if_test_destination_cannot_be_replaced(tmp_path):
    train_path = tmp_path / "train.csv"
    old_train = b"Target\nGraduate\n"
    train_path.write_bytes(old_train)
    test_destination = tmp_path / "test.csv"
    test_destination.mkdir()
    partition = pd.DataFrame({"Target": ["Dropout"]})

    with pytest.raises(OSError):
        save_split(partition, partition, tmp_path)

    assert train_path.read_bytes() == old_train
    assert test_destination.is_dir()
    assert sorted(path.name for path in tmp_path.iterdir()) == ["test.csv", "train.csv"]
