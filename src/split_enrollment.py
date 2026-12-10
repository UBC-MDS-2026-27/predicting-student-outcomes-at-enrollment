"""Create a reproducible enrollment train/test split."""

import pandas as pd
from sklearn.model_selection import train_test_split


def split_enrollment(
    enrollment: pd.DataFrame, seed: int = 522
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split enrollment records 80/20, stratifying by student outcome.

    Parameters
    ----------
    enrollment : pandas.DataFrame
        Validated enrollment records with a non-missing ``Target`` column.
    seed : int, default 522
        Random seed used to reproduce the split.

    Returns
    -------
    tuple of pandas.DataFrame
        Training and test records, with the original columns and row indices.

    Raises
    ------
    ValueError
        If Target is missing, contains missing values, or an outcome cannot be
        represented in both partitions.
    """
    if "Target" not in enrollment or enrollment["Target"].isna().any():
        raise ValueError("Enrollment data must have a complete Target column.")

    outcomes = enrollment["Target"]
    counts = outcomes.value_counts()
    if counts.empty or (counts < 2).any():
        raise ValueError("Each outcome needs at least two records to split the data.")

    train, test = train_test_split(
        enrollment, test_size=0.20, random_state=seed, stratify=outcomes
    )
    expected = set(outcomes)
    if set(train["Target"]) != expected or set(test["Target"]) != expected:
        raise ValueError("The 80/20 split must contain every outcome in both sets.")

    return train, test
