"""Tests for the training outcome summary."""

import pandas as pd
import pytest

from src.summarize_outcomes import summarize_outcomes


def test_balanced_outcomes():
    labels = pd.Series(["Dropout", "Enrolled", "Graduate"])

    result = summarize_outcomes(labels)

    assert result.columns.tolist() == [
        "Outcome", "Students", "Percentage"
    ]
    assert result["Outcome"].tolist() == [
        "Dropout", "Enrolled", "Graduate"
    ]
    assert result["Students"].tolist() == [1, 1, 1]
    assert result["Percentage"].tolist() == pytest.approx(
        [100 / 3, 100 / 3, 100 / 3]
    )


def test_unequal_outcomes():
    labels = pd.Series(["Graduate", "Dropout", "Enrolled", "Dropout"])

    result = summarize_outcomes(labels)

    assert result["Outcome"].tolist() == [
        "Dropout", "Enrolled", "Graduate"
    ]
    assert result["Students"].tolist() == [2, 1, 1]
    assert result["Percentage"].tolist() == pytest.approx(
        [50.0, 25.0, 25.0]
    )


def test_absent_class_has_zero():
    labels = pd.Series(["Dropout", "Graduate"])

    result = summarize_outcomes(labels)

    assert result["Outcome"].tolist() == [
        "Dropout", "Enrolled", "Graduate"
    ]
    assert result["Students"].tolist() == [1, 0, 1]
    assert result["Percentage"].tolist() == pytest.approx(
        [50.0, 0.0, 50.0]
    )


def test_unknown_label_raises_error():
    labels = pd.Series(["Dropout", "Unknown"])

    with pytest.raises(ValueError, match="unknown"):
        summarize_outcomes(labels)


def test_missing_label_raises_error():
    labels = pd.Series(["Dropout", None])

    with pytest.raises(ValueError, match="missing"):
        summarize_outcomes(labels)


def test_empty_labels_raise_error():
    labels = pd.Series([], dtype="object")

    with pytest.raises(ValueError, match="empty"):
        summarize_outcomes(labels)


def test_non_series_raises_error():
    with pytest.raises(TypeError, match="pandas Series"):
        summarize_outcomes(["Dropout", "Graduate"])
