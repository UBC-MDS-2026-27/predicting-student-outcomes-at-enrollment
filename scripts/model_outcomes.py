"""Fit the baseline and tuned logistic regression models and save the results."""

from pathlib import Path
import sys
import click
import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import cross_validate, GridSearchCV
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import (
    f1_score,
    ConfusionMatrixDisplay,
    accuracy_score,
    classification_report,
    precision_score,
    recall_score,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.check_outcome_shares import check_outcome_shares

categorical_features = ["Course", "Application mode"]
numeric_features = ["Age at enrollment", "Admission grade"]
binary_features = ["Scholarship holder"]
predictors = categorical_features + numeric_features + binary_features

preprocessor = ColumnTransformer(
    [
        ("categorical", OneHotEncoder(handle_unknown="ignore"), categorical_features),
        ("numeric", StandardScaler(), numeric_features),
        ("binary", "passthrough", binary_features),
    ]
)


# define cv
cv = 5


# helper function for cross validation
def mean_std_cross_val_scores(model, X, y, **kwargs):
    scores = pd.DataFrame(cross_validate(model, X, y, **kwargs))
    summary = pd.concat(
        [scores.mean().add_suffix("_mean"), scores.std(ddof=0).add_suffix("_std")]
    )
    return summary


# Data validation checks (9-11 from Milestone 3 doc), adapted from https://ubc-dsci.github.io/reproducible-and-trustworthy-workflows-for-data-science/lectures/data-validation-python-pointblank.html


def max_feature_target_corr(df):
    """The largest correlation between a predictor and an outcome."""
    features = df.drop(columns="Target")
    return max(
        features.corrwith(df["Target"].eq(label).astype(int)).abs().max()
        for label in ["Dropout", "Enrolled", "Graduate"]
    )


def max_feature_feature_corr(df):
    """The largest correlation between two features."""
    corr = df.drop(columns="Target").corr().abs()
    return corr.mask(np.eye(len(corr), dtype=bool)).max().max()


@click.command()
@click.option(
    "--train",
    "train_path",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Training CSV from prepare_data.py",
)
@click.option(
    "--test",
    "test_path",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Test CSV from prepare_data.py.",
)
@click.option(
    "--output-dir",
    required=True,
    type=click.Path(file_okay=False, path_type=Path),
    help="Folder for the saved tables and figure.",
)
@click.option(
    "--seed", default=522, show_default=True, help="Random seed for the model."
)
def main(train_path, test_path, output_dir, seed):
    """Fit the baseline and logistic regression models and save their results."""
    # load the train and test set and split into variables and target
    train = pd.read_csv(train_path)
    test = pd.read_csv(test_path)
    X_train, y_train = train[predictors], train["Target"]
    X_test, y_test = test[predictors], test["Target"]
    output_dir.mkdir(parents=True, exist_ok=True)

    # Data validation function calls

    # previously features + target were not ohe for pearson correlation checks. This caused variables like course code to give more weight to higher course codes (1000 vs 10).
    # added one hot encoding to fix this, as per TA's suggestion and reviewer.
    var_ohe = pd.get_dummies(
        train[predictors + ["Target"]], columns=categorical_features, dtype=int
    )

    if not check_outcome_shares(train):
        raise click.ClickException(
            "Check 9 failed. Training outcomes must be Dropout, Enrolled or "
            "Graduate, with no missing values and at least 10% of rows per class."
        )

    if max_feature_target_corr(var_ohe) >= 0.9:
        raise click.ClickException(
            "Check 10 failed: The correlation between one of the predictors and one of the outcomes exceeds the threshold of 0.9."
        )

    if max_feature_feature_corr(var_ohe) >= 0.99:
        raise click.ClickException(
            "Check 11 failed: two (or more) predictors are nearly identical (correlation >= 0.99)."
        )

    # chosen models, baseline and lr
    models = {
        "Baseline (most frequent class)": DummyClassifier(strategy="most_frequent"),
        "Logistic Regression (default param)": LogisticRegression(
            max_iter=1000, random_state=seed
        ),
    }

    # define and build results using preprocessor and helper function
    results_dict = {}
    for name, model in models.items():
        pipe = make_pipeline(preprocessor, model)
        results_dict[name] = mean_std_cross_val_scores(
            pipe, X_train, y_train, cv=cv, scoring="f1_macro", return_train_score=True
        )

    pipe = make_pipeline(preprocessor, models["Logistic Regression (default param)"])

    # define hyperparameter's to try
    param_grid = {
        "logisticregression__C": [0.001, 0.01, 0.1, 1, 10, 100],
        "logisticregression__class_weight": [None, "balanced"],
    }

    # only 2 hyperparameters so gridsearch, define
    search = GridSearchCV(
        pipe, param_grid, cv=cv, scoring="f1_macro", return_train_score=True
    )

    # fit the gridsearch to the training data
    search.fit(X_train, y_train)

    # create a results table, ranked by validation macro F1
    results = pd.DataFrame(search.cv_results_)
    cv_table = (
        results[
            [
                "rank_test_score",
                "param_logisticregression__C",
                "param_logisticregression__class_weight",
                "mean_test_score",
                "std_test_score",
                "mean_train_score",
            ]
        ]
        .rename(
            columns={
                "rank_test_score": "Rank",
                "param_logisticregression__C": "C",
                "param_logisticregression__class_weight": "Class Weight",
                "mean_test_score": "Validation Macro F1",
                "std_test_score": "Validation Std",
                "mean_train_score": "Train Macro F1",
            }
        )
        .sort_values("Rank")
    )
    cv_table["Class Weight"] = cv_table["Class Weight"].fillna("none")

    cv_table.to_csv(output_dir / "model_tuning.csv", index=False)

    # add the tuned model to results_dict
    results_dict["Logistic Regression (tuned)"] = mean_std_cross_val_scores(
        search.best_estimator_,
        X_train,
        y_train,
        cv=cv,
        scoring="f1_macro",
        return_train_score=True,
    )

    results_df = (
        pd.DataFrame(results_dict)
        .round(4)
        .T[["test_score_mean", "test_score_std", "train_score_mean"]]
        .rename(
            columns={
                "test_score_mean": "Validation macro F1",
                "test_score_std": "Validation Std",
                "train_score_mean": "Training macro F1",
            }
        )
    )
    results_df.to_csv(output_dir / "model_cv_scores.csv", index_label="Model")

    baseline = models["Baseline (most frequent class)"]
    baseline.fit(X_train, y_train)
    baseline_pred = baseline.predict(X_test)
    lr_pred = search.best_estimator_.predict(X_test)

    test_results = pd.DataFrame(
        {
            "Accuracy": [
                accuracy_score(y_test, baseline_pred),
                accuracy_score(y_test, lr_pred),
            ],
            "Macro Precision": [
                precision_score(
                    y_test, baseline_pred, average="macro", zero_division=0
                ),
                precision_score(y_test, lr_pred, average="macro", zero_division=0),
            ],
            "Macro Recall": [
                recall_score(y_test, baseline_pred, average="macro"),
                recall_score(y_test, lr_pred, average="macro"),
            ],
            "Macro F1": [
                f1_score(y_test, baseline_pred, average="macro"),
                f1_score(y_test, lr_pred, average="macro"),
            ],
        },
        index=["Baseline (most frequent)", "Logistic Regression (tuned)"],
    )

    test_results.to_csv(output_dir / "model_test_scores.csv", index_label="Model")

    report = classification_report(
        y_test, lr_pred, labels=["Dropout", "Enrolled", "Graduate"], output_dict=True
    )

    per_class_results = (
        pd.DataFrame(report)
        .drop(columns=["accuracy", "macro avg", "weighted avg"])
        .T.rename(
            columns={
                "precision": "Precision",
                "recall": "Recall",
                "f1-score": "F1",
                "support": "# students",
            }
        )
    )
    per_class_results["# students"] = per_class_results["# students"].astype(int)
    per_class_results.to_csv(output_dir / "model_per_class.csv", index_label="Outcome")

    matrix = ConfusionMatrixDisplay.from_predictions(
        y_test, lr_pred, labels=["Dropout", "Enrolled", "Graduate"], cmap="Blues"
    )

    pd.DataFrame(
        matrix.confusion_matrix,
        index=matrix.display_labels,
        columns=matrix.display_labels,
    ).to_csv(output_dir / "model_confusion_counts.csv", index_label="Actual outcome")

    matrix.figure_.savefig(output_dir / "model_confusion_matrix.png")

    # show possabilities for an advisor
    # fix as per : https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/40#issuecomment-7541237280
    dropout_column = list(search.classes_).index("Dropout")
    dropout_prob = search.best_estimator_.predict_proba(X_test)[:, dropout_column]
    ranked_drop = pd.DataFrame(
        {"actual": y_test, "prob_dropout": dropout_prob}
    ).sort_values("prob_dropout", ascending=False)

    outreach = []
    for share in [0.1, 0.2, 0.3]:
        contacted = int(share * len(ranked_drop))
        reached = (ranked_drop["actual"].head(contacted) == "Dropout").sum()
        outreach.append(
            {
                "Capacity": share,
                "Students contacted": contacted,
                "Dropouts reached": reached,
                "Precision": reached / contacted,
            }
        )
    pd.DataFrame(outreach).to_csv(
        output_dir / "model_outreach_capacity.csv", index=False
    )


if __name__ == "__main__":
    main()
