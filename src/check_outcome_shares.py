"""Validate the distribution of training outcomes."""

import pandas as pd


def check_outcome_shares(training_data: pd.DataFrame) -> bool:
    """Check that training labels are valid and each outcome has at least a 10% share.

    Parameters
    ----------
    training_data : pandas.DataFrame
        Training records with one outcome per row in the Target column.

    Returns
    -------
    bool
        True if Dropout, Enrolled and Graduate each represent at least 10%
        of all rows. Empty data, missing values and unexpected labels fail.

    Raises
    ------
    KeyError
        If the Target column is missing.
    """
    target = training_data["Target"]
    expected = ["Dropout", "Enrolled", "Graduate"]

    if target.empty or not target.isin(expected).all():
        return False

    counts = target.value_counts().reindex(expected, fill_value=0)
    return bool((10 * counts >= len(target)).all())
