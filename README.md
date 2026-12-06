# Predicting academic outcomes from student enrollment records

**DSCI 522 · Group 5**

Bodie (YiChuan) Li, Colby Yurkiw, Ganiyat Adekunle, and Rupesh Patel

How well can information available at enrollment predict whether a student will drop out, remain enrolled, or graduate by the end of their program’s normal duration? We trained a logistic regression model using five enrollment predictors. On 885 students held out for testing, it scored 0.509 on macro F1, a measure that gives each outcome equal weight. Always predicting graduation scored 0.222. The model identified 145 of the 284 students who dropped out. An adviser who relied on its predictions alone would therefore miss nearly half the students they hoped to reach.

Read the report online without installing anything:

[Read the published report](https://ubc-mds-2026-27.github.io/predicting-student-outcomes-at-enrollment/) · [Quarto source](reports/student-academic-outcomes.qmd) · [Report HTML](reports/student-academic-outcomes.html)

## Usage

To keep the analysis reproducible, we use a Docker container with the same software and package versions for everyone. You can find the image on Docker Hub at [rjcrystal786/predicting-student-outcomes-at-enrollment](https://hub.docker.com/r/rjcrystal786/predicting-student-outcomes-at-enrollment)

## Reproduce the analysis

### 1. Install prerequisites

Install [Git](https://git-scm.com/downloads) and [Docker Desktop](https://www.docker.com/products/docker-desktop/). Start Docker Desktop before continuing. On Windows, make sure Docker Desktop uses Linux containers. Python, uv, Quarto, and the project dependencies run inside the container, so you do not need to install them separately on your computer.

### 2. Clone the repository

On Windows, open Git Bash. On macOS, open Terminal. Clone the repository and enter its directory:

```sh
git clone https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment.git
cd predicting-student-outcomes-at-enrollment
```

Run the remaining commands from this directory.

### 3. Check your SSH key

The container setup requires an SSH public key on your computer. Check whether the default Ed25519 public key exists:

```sh
ls ~/.ssh/id_ed25519.pub
```

If the command prints the file path, your public key already exists. Skip Step 3.1 and continue to **Step 4: Pull the Docker image**.

If the command reports “No such file or directory,” complete Step 3.1 before continuing.

#### 3.1. Create a key if needed

Create an SSH key:

```sh
ssh-keygen -t ed25519
```

Accept the default file location and follow the prompts. Do not overwrite an existing key. Confirm that the public key now exists:

```sh
ls ~/.ssh/id_ed25519.pub
```

Once the command prints the file path, continue to **Step 4: Pull the Docker image**.

### 4. Pull the Docker image

From the repository’s root directory, download the Docker image pinned in `docker-compose.yml`:

```sh
docker compose pull
```

Wait for the download to finish successfully before continuing to Step 5.

### 5. Download the data

Run all commands below from the repository root, in order. Continue to the next step only when the current command succeeds.

```sh
docker compose run --rm analysis-env uv run python scripts/download_data.py --url "https://archive.ics.uci.edu/static/public/697/predict+students+dropout+and+academic+success.zip" --output data/raw/data.csv
```

This downloads the UCI dataset and saves the original semicolon-delimited CSV to `data/raw/data.csv`. Internet access is required for this step.

The `--rm` option removes each container after its command finishes. Generated files remain in your local repository because the project directory is mounted into the container.

### 6. Validate and split the data

Before splitting, the preparation script uses Pandera to check category codes and numeric ranges. Invalid values stop execution before output files are written. Category codes and grade limits follow the UCI data dictionary. Additional project plausibility bounds are 14–100 years for enrollment age, −20–30 for inflation, and −20–20 for GDP. These bounds are fixed rules, not estimated from the training or test data.
```sh
docker compose run --rm analysis-env uv run python scripts/prepare_data.py --input data/raw/data.csv --output-dir data/processed --seed 522
```

This checks the raw records, removes semester-performance columns, and creates a stratified training/test split. With seed 522, it saves:

- `data/processed/train.csv`: 3,539 students.
- `data/processed/test.csv`: 885 students.

Each file contains 24 candidate predictors and `Target`. Exploration and model development use the training data; the test data are reserved for final evaluation.

### 7. Generate the exploratory analysis

```sh
docker compose run --rm analysis-env uv run python scripts/eda.py --input data/processed/train.csv --output-dir results
```

The script reads only the training data and saves five figures and six tables in `results/`.

Figures:

- `eda_outcomes.png`
- `eda_entry_intervals.png`
- `eda_entry_boxplots.png`
- `eda_application_routes.png`
- `eda_programs.png`

Tables:

- `eda_training_profile.csv`
- `eda_outcome_summary.csv`
- `eda_entry_summary.csv`
- `eda_application_routes.csv`
- `eda_program_summary.csv`
- `eda_financial_summary.csv`

### 8. Train and evaluate the models

```sh
docker compose run --rm analysis-env uv run python scripts/model_outcomes.py --train data/processed/train.csv --test data/processed/test.csv --output-dir results --seed 522
```

This fits and evaluates the baseline and logistic regression models, including cross-validation and hyperparameter tuning. It saves these outputs in `results/`:

- `model_tuning.csv`
- `model_cv_scores.csv`
- `model_test_scores.csv`
- `model_per_class.csv`
- `model_confusion_matrix.png`

### 9. Render the report

After all four scripts finish successfully, run:

```sh
docker compose run --rm analysis-env uv run quarto render
```

The report reads the saved figures and tables. Rendering does not download the dataset, recreate the split, or fit the models.

### 10. Open the report

Open `reports/student-academic-outcomes.html` in your browser. Check that the figures and tables display correctly.

Rerunning the scripts replaces outputs with the same filenames.

### Script help

To see the arguments accepted by each script, run:

```sh
docker compose run --rm analysis-env uv run python scripts/download_data.py --help
docker compose run --rm analysis-env uv run python scripts/prepare_data.py --help
docker compose run --rm analysis-env uv run python scripts/eda.py --help
docker compose run --rm analysis-env uv run python scripts/model_outcomes.py --help
```

For container development, dependency updates, and report publishing, see [CONTRIBUTING.md](CONTRIBUTING.md).

## Dependencies

Install [Docker](https://www.docker.com/) to run the analysis in a container.

The repository’s [Dockerfile](Dockerfile) builds the image with Quarto, uv, Python, and the Python packages listed in [pyproject.toml](pyproject.toml). The [uv.lock](uv.lock) file records the exact package versions.

## Dataset

Realinho, V., Vieira Martins, M., Machado, J., & Baptista, L. (2021). *Predict Students’ Dropout and Academic Success* [Dataset]. UCI Machine Learning Repository. [DOI 10.24432/C5MC89](https://doi.org/10.24432/C5MC89).

The original data contain 4,424 student records across 17 undergraduate programs at the Polytechnic Institute of Portalegre in Portugal. We randomly assigned 3,539 students to the training set and 885 to the test set, preserving the proportions of the three outcomes. We removed 12 first- and second-semester columns from both files because those observations occur after enrollment, and trimmed whitespace from column names. The source data and these derived files are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## AI use

During Milestone 3, our team used AI tools to support script development, troubleshoot errors, and improve documentation. AI assistance included suggestions for moving existing analysis into command-line scripts, saving outputs, and documenting the workflow. Contributors made sure to understand and verify all AI-assisted work through code review, execution, and inspection of results. Team members make the analytical decisions and review and merge changes.

Our team decided which predictors to include, how to interpret the results, and which suggested changes to keep. Team members opened the issues and pull requests, reviewed one another’s changes, and made the merge decisions. Our [AI instructions](AGENT.md) describe the tutoring approach we adopted, and our [contributor policy](CONTRIBUTING.md#ai-use-policy) explains how contributors disclose and verify AI-assisted work.

Examples of questions we discussed with AI included:

- Why should we exclude semester performance when predicting outcomes at enrollment?
- What is causing the Matplotlib deprecation warning in the age and admission-grade boxplots?

## Licenses

The analysis code uses the MIT License. The report text and figures use Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0). Both full license texts are in [LICENSE.md](LICENSE.md).
