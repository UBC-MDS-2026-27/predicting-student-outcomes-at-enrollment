## Milestone 4

### Validate training outcomes before model fitting

@Abbiefied addressed [peer review item 2 from @rshanhluf16](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/40#issuecomment-7562991088). The previous check accepted a misspelling such as `Gradute` if the training data still contained three groups and each accounted for at least 10% of the rows.

- Moved the outcome check from `scripts/model_outcomes.py` into `src/check_outcome_shares.py` and renamed the function from `target_shares_ok` to `check_outcome_shares`.
- Updated the helper to require the exact labels `Dropout`, `Enrolled`, and `Graduate` and reject missing values. It preserves the existing rule that each outcome must represent at least 10% of all training rows.
- Updated `scripts/model_outcomes.py` to call the helper on the training split before fitting and to explain the expected labels and minimum share when validation fails.
- Added nine test cases in `tests/test_check_outcome_shares.py`, including the reported typo, a class at exactly 10%, a class below 10%, and a missing `Target` column.
- Added `src/check_outcome_shares.py` as a prerequisite of the model outputs in `Makefile` so editing the helper triggers a model rebuild.

[Project issue #92](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/issues/92)