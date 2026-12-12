# Changelog

## Milestone 4

### Organize project documentation in the docs directory

The TA feedback on repository organization (Gradescope, Milestone 1)
suggested moving the meeting notes into the `docs/` directory to
keep the repository root tidy.

@Abbiefied moved `MEETING_NOTES.md`, `MILESTONE_4_HANDOFFS.md`
and `TEAM_CONTRACT_WORKLOAD.md` into `docs/` to consolidate
team documentation and improve repository navigation.

[Meeting notes](docs/MEETING_NOTES.md) · [Milestone 4 handoffs](docs/MILESTONE_4_HANDOFFS.md) · [Team contract workload](docs/TEAM_CONTRACT_WORKLOAD.md)

### Proofread the reader instructions

The TA feedback on the README (Gradescope, Milestone 1) found spelling and grammar errors. After the Make instructions landed, @Bodie946 proofread the whole README, ran a spell check on its prose and read the steps as a new reader would. The changes fix the grammar in the AI use paragraph (“my dividing” is now “by dividing it”), name the container command in full when telling readers to rerun `make all`, say which file holds the `summarize_outcomes` helper, and make the Dockerfile dependency note use the same “Docker Desktop” name as Step 1. All commands remain copyable.

[Pull request #123](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/pull/123)

### Give dependent tasks deadlines and named reviewers

TA feedback on the team contract (Gradescope, Milestone 1) identified missing handoff times and named reviewers. @datasci201195 added a [Milestone 4 handoff schedule](docs/MILESTONE_4_HANDOFFS.md) with owners, recipients, internal deadlines and reviewers. The schedule retains the eight-hour review window and requires contributors and reviewers to record the checks they ran. [Original contract in issue #29](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/issues/29)

### Keep the boxplots and remove the overlapping interval plot

@michaelchan0491 noted in [peer review item 2](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/40#issuecomment-7539954798) that the median-and-interval plot and the boxplots both show medians and the middle 50% of each group. The boxplots also show the whiskers and outliers used in the discussion, so @Bodie946 kept them and removed `eda_entry_intervals.png`. The change removes the plot from `src/eda_entry.py` and the Makefile, updates the report text and the `@fig-entry-box` references, and changes the EDA tests and README from five figures to four. The quartiles that the interval plot drew remain in `eda_entry_distribution.csv`. `make all` still builds the report, and the rendered HTML has no broken figure links.

[Pull request](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/pull/122)

### Break the EDA script into focused functions

A TA gave verbal feedback on the EDA script on Wednesday of Milestone 4 week, saying it was hard to follow because it mixed data summaries, plotting and file output. @Bodie946 moved each EDA section into its own helper in `src/eda_*.py` (`write_profile`, `write_outcomes`, `write_entry`, `write_routes`, `write_programs` and `write_financial`). `scripts/eda.py` now only reads the options and the training data, calls the helpers in order and reports progress. New tests in `tests/test_eda_sections.py` and `tests/test_eda_cli.py` use small fixtures to check each helper’s output files and tables, the missing-column errors, the unchanged input data and the command-line entry point. The Makefile lists `src/eda_*.py` as a prerequisite of the EDA outputs. In the pinned Docker image, the six CSVs and five PNGs produced before and after the refactor were byte-for-byte identical. The full test suite reports 60 passed on `main` (commit `595d4d9`).

[Pull request #90](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/pull/90)

### Tell outside users where to ask for help

@michaelchan0491 noted in [peer review item 1](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/40#issuecomment-7539954798) that CONTRIBUTING.md explained how to report bugs and suggest changes but gave no route for a usage question. @Bodie946 added a “Getting help” section that tells readers to open an issue in the project tracker with a title starting “Question:”, lists what to include, and links to both the new-issue page and the existing issues.

[Pull request #120](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/pull/120)

### Correct the remaining Code of Conduct typos

The TA feedback on the Code of Conduct (Gradescope, Milestone 1) pointed out two punctuation errors. @Bodie946 added the missing space in “behaviour. They” and the final period on the meeting-times bullet, then proofread the rest of the policy for similar slips and found none. The rendered Markdown on GitHub shows both fixes.

[Pull request #119](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/pull/119)

### Publish a PDF alongside the HTML report

The TA asked where readers could find the report’s “Other Formats” link (Gradescope, Milestone 2). @Abbiefied added a PDF option to the Quarto report and updated Make to build both formats and copy them into the GitHub Pages directory. Readers can open the printable report from the HTML sidebar. The PDF arranges the four authors in two columns so adjacent affiliations have room to wrap.

[Project issue #111](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/issues/111)

### Read reported sample sizes and results from saved outputs

@Abbiefied replaced typed results in the Summary, Methods, Results, Discussion, and figure captions with inline Python expressions. The tables and text share the same unrounded source values. The EDA script now exports age and grade distributions, and the model script saves the exact counts behind the confusion-matrix figure. Make tracks both CSVs when building the report.

[Project issue #109](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/issues/109)

### Add author affiliations to the report

@Abbiefied addressed [peer review item 4 from @Rohan-CH](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/40#issuecomment-7538949081). Added the University of British Columbia as a shared affiliation in the Quarto author metadata and linked all four authors to it.

[Project issue #107](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/issues/107)

### Make the weekly workload adjustable

TA feedback on the team contract (Gradescope, Milestone 1) questioned whether the six-hour cap left enough time for development, review and testing. Added a [workload addendum](docs/TEAM_CONTRACT_WORKLOAD.md) that uses six hours as a planning estimate and explains how to flag overruns, redistribute work, and confirm revised handoffs. Increases to the agreed workload still require team agreement. [Original contract in issue #29](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/issues/29)

### Number report tables and hide the display index

@Abbiefied addressed [peer review item 2 from @Rohan-CH](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/40#issuecomment-7538949081). All six report tables now have Quarto captions and labels, and the text links to them by label. The HTML tables omit the pandas display index while retaining the saved CSV columns, including the tuning rank, model names, and outcomes.

[Project issue #96](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/issues/96)

### Test preparation validation and the training and test CSV exports

@datasci201195 addressed [peer review item 4 from @AliceZYJ26](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/40#issuecomment-7541237280), which asked for focused tests of data preparation, including whether `save_split()` writes both files. Added four tests that check the CSV contents, overwrite behavior, one-record partitions and restoration of the previous training CSV when the test CSV cannot be replaced.

Added five split tests covering stratification, seed reproducibility and small or sparse classes. Added five raw-record validation tests covering valid inputs and clear errors for invalid category codes, misspelled outcome labels and duplicate raw records. The full Docker suite passed with 56 tests when the validation tests were added.

[Split tests PR #99](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/pull/99) · [CSV export tests PR #100](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/pull/100) · [Raw record validation tests PR #105](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/pull/105)

### Run the analysis from a fresh clone with Make

@colbyy03 addressed [peer review item 2 from @AliceZYJ26](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/40#issuecomment-7541237280), which asked for one command to run the scripts in order and update the published report. Added the Makefile with `all`, `clean` and `publish` targets. @Bodie946 updated the README with the Make commands and the container test command.

@Bodie946 verified the revised instructions in a fresh clone on Windows 11 (Git Bash, Docker Desktop, Linux containers) at commit `595d4d9` with image `rjcrystal786/predicting-student-outcomes-at-enrollment:sha-eb506e2`. `make all` built the report and published `docs/index.html` and the PDF. A second `make all` ran no steps. After deleting `results/model_per_class.csv`, `make all` regenerated it. `pytest` reported `60 passed`. `make clean` preserved `docs/`, and `make all` rebuilt the outputs afterward. This check covered Windows only; macOS has not been tested.

[Makefile PR #88](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/pull/88) · [README PR #90](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/pull/90)

### Validate training outcomes before model fitting

@Abbiefied addressed [peer review item 2 from @rshanhluf16](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/40#issuecomment-7562991088). The previous check accepted a misspelling such as `Gradute` if the training data still contained three groups and each accounted for at least 10% of the rows.

- Moved the outcome check from `scripts/model_outcomes.py` into `src/check_outcome_shares.py` and renamed the function from `target_shares_ok` to `check_outcome_shares`.
- Updated the helper to require the exact labels `Dropout`, `Enrolled`, and `Graduate` and reject missing values. It preserves the existing rule that each outcome must represent at least 10% of all training rows.
- Updated `scripts/model_outcomes.py` to call the helper on the training split before fitting and to explain the expected labels and minimum share when validation fails.
- Added nine test cases in `tests/test_check_outcome_shares.py`, including the reported typo, a class at exactly 10%, a class below 10%, and a missing `Target` column.
- Added `src/check_outcome_shares.py` as a prerequisite of the model outputs in `Makefile` so editing the helper triggers a model rebuild.

[Project issue #92](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/issues/92)

### Clarify private conduct reporting and escalation

TA feedback identified a mismatch between the reporting instructions and the acknowledgment in the Code of Conduct (Gradescope, Milestone 1). The updated policy names Abbie as the primary team contact and Rupesh as the backup, gives a private Slack route, and explains when to contact course staff directly. [Updated reporting instructions](CODE_OF_CONDUCT.md#reporting-concerns) · [Earlier contact update in PR #40](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/pull/40)

### Cite project software and generate the report bibliography

@Abbiefied addressed the TA’s feedback on missing software citations and
inconsistent reference formatting (Gradescope, Milestone 1), together with
[peer review item 3 from @Rohan-CH](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/40#issuecomment-7538949081).

- Added `reports/references.bib` and replaced the manually numbered references
  with Quarto citations. Preserved the DOIs for the UCI dataset and its paper.
- Cited the tools used for data preparation, modeling, visualization, testing,
  rendering, and publishing where the report explains their roles.
- Added the bibliography to the report rule in `Makefile` so changing a
  reference triggers a new render.

[Project issue #94](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/issues/94)

### One hot encode categorical predictors in checks 10 and 11

@colbyy03 addressed [peer review item 1 from @rshanhluf16](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/40#issuecomment-7562991088), which our TA also asked us to fix during Week 4 lab session. Checks 10 and 11 treated the numeric codes of categorical predictors such as `Course` and `Application mode` as quantities, so the Pearson correlations depended on how the categories were numbered.

- Followed our TA's advice of one-hot encoding `Course` and `Application mode` with `pd.get_dummies()` before the checks (10, 11), instead of using Cramer's V as the reviewer suggested. Now, each category gets it's own 0/1 column so renumbering the categories no longer changes the result.
- Restricted checks 10 and 11 to our models actual 5 predictors instead of using all 24 columns in the training file.
- Confirmed that `make all` passes both checks and model results are unchanged.

[Project issue #97](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/issues/97)

### Describe what the tuned validation score estimates

@colbyy03 addressed [peer review item 1 from @AliceZYJ26](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/40#issuecomment-7541237280), that the validation score reuses the folds that chose hyperparameters.

- Added distinction that folds were reused and may be optimistic in `reports/student-academic-outcomes.qmd` 
- Noted in the comparison to the test set that the tuning-stage score is optimistic in `reports/student-academic-outcomes.qmd` 
- Added note to captions that these are tuning-stage scores in `reports/student-academic-outcomes.qmd` 

[Pull request #129](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/pull/129)

### Explain the unexplained 17 exlcuded predictors

@colbyy03 addressed [peer review item 3 from @michaelchan0491](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/40#issuecomment-7539954798), which noted that only 2 of the 19 excluded predictors were explained.

- Added a paragraph to `reports/student-academic-outcomes.qmd` which explains why we chose only 5 predictors
- Noted that exploring more features is a future addition
- Listed the predictors unused

[Pull request #129](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/pull/129)

### Compare class errors using within class percentages

@colbyy03 addressed [peer review item 3 from @rshanhluf16](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/40#issuecomment-7562991088), which suggested raw counts in the confusion matrix were hard to compare due to different test class sizes

- Added an additional confusion matrix to `reports/student-academic-outcomes.qmd` which includes model test predictions as a % for each outcome. Each row is divided by the number of test students with that outcome.
- Compared these results to the computed recall and ensured they were equal.

[Pull request #129](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/pull/129)

### Include a section to evaluate how an advisor would practically use our model

@colbyy03 addressed [peer review item 3 from @AliceZYJ26](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/40#issuecomment-7541237280), which suggested we show how an advisor can actually use our model and its performance.

- Updated `scripts/model_outcomes.py` to produce a table which shows students contacted and how many were dropouts for 10%, 20% and 30% capacity.
- Updated `Makefile` to include the output of the script, and the table (csv) as an input to the report
- Added a section to `reports/student-academic-outcomes.qmd` that displays and explains the study

[Pull request #129](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/pull/129)

