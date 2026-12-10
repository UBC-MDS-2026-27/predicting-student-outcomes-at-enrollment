"""Summarize student outcomes from training labels."""

import pandas as pd


def summarize_outcomes(labels):
    """Calculate counts and percentages for each student outcome.

    Parameters
    ----------
    labels : pandas.Series
        Nonempty training labels containing only "Dropout",
        "Enrolled", or "Graduate", with no missing values.

    Returns
    -------
    pandas.DataFrame
        Columns Outcome, Students, and Percentage, ordered as
        Dropout, Enrolled, Graduate. Absent classes receive a
        count and percentage of zero.

    Raises
    ------
    TypeError
        If labels is not a pandas Series.
    ValueError
        If labels is empty or contains missing or unknown labels.
    """
    if not isinstance(labels, pd.Series):
        raise TypeError("labels must be a pandas Series.")

    if labels.empty:
        raise ValueError("labels must not be empty.")

    if labels.isna().any():
        raise ValueError("labels must not contain missing values.")

    classes = ["Dropout", "Enrolled", "Graduate"]

    if not labels.isin(classes).all():
        raise ValueError(
            "labels contains unknown outcomes; expected only "
            "'Dropout', 'Enrolled', or 'Graduate'."
        )

    counts = labels.value_counts().reindex(classes, fill_value=0)

    return pd.DataFrame(
        {
            "Outcome": classes,
            "Students": counts.to_numpy(),
            "Percentage": (100 * counts / len(labels)).to_numpy(),
        }
    )
