# Predicting academic outcomes from student enrollment records

**DSCI 522 · Group 5**

Bodie (YiChuan) Li, Colby Yurkiw, Ganiyat Adekunle, and Rupesh Patel

How well can information available at enrollment predict whether a student will drop out, remain enrolled, or graduate by the end of their program’s normal duration? We trained a logistic regression model using five enrollment predictors. On 885 students held out for testing, it scored 0.509 on macro F1, a measure that gives each outcome equal weight. Always predicting graduation scored 0.222. The model identified 145 of the 284 students who dropped out. An adviser who relied on its predictions alone would therefore miss nearly half the students they hoped to reach.

Read the report online without installing anything:

[Read the published report](https://ubc-mds-2026-27.github.io/predicting-student-outcomes-at-enrollment/) · [Quarto source](reports/student-academic-outcomes.qmd) · [Report HTML](docs/index.html)

## Usage

To keep the analysis reproducible, we use a Docker container with the same software and package versions for everyone. You can find the image on Docker Hub at [rjcrystal786/predicting-student-outcomes-at-enrollment](https://hub.docker.com/r/rjcrystal786/predicting-student-outcomes-at-enrollment).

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

### 5. Run the complete analysis

From the repository root, run the full pipeline inside the container:

```sh
docker compose run --rm analysis-env make all
```

The [Makefile](Makefile) downloads the UCI dataset, validates and splits the records, generates the exploratory figures and tables, fits and evaluates the models, renders the Quarto report, and copies both the HTML and PDF into `docs/`. Internet access is required when the raw dataset needs to be downloaded. Continue only after the command finishes successfully.

Before splitting, the preparation script checks category codes and numeric ranges with Pandera. It removes semester-performance columns and creates a stratified split with seed 522. The resulting `data/processed/train.csv` contains 3,539 students, and `data/processed/test.csv` contains 885 students. Each file contains 24 candidate predictors and `Target`. Exploration and model development use the training data; the test data are reserved for final evaluation.

The EDA script calls one documented function per section in `src/eda_*.py`, and the outcomes section also uses the `summarize_outcomes` helper in `src/summarize_outcomes.py`. Together they save four figures and seven tables in `results/`. The modeling script saves its evaluation tables, labeled confusion counts, and confusion-matrix figure in the same directory. The report reads these saved outputs.

The `--rm` option removes the temporary container when the command finishes. Generated files remain in your local repository because Compose mounts the project directory into the container. Make uses file targets and prerequisites to determine which steps need to run when data, scripts, or EDA helpers change. After making changes, run the same `docker compose run --rm analysis-env make all` command again.

### 6. Open and publish the report

Open `docs/index.html` in your browser to inspect the local copy prepared for GitHub Pages. Under **Other Formats**, choose **PDF** to open the printable report. The local PDF is `docs/student-academic-outcomes.pdf`. Check that figures, tables, citations, and cross-references display correctly.

The `publish` target is included in `make all`; it copies the HTML to `docs/index.html`, copies the PDF alongside it, and creates `docs/.nojekyll`. To request that target separately, run:

```sh
docker compose run --rm analysis-env make publish
```

These commands update local files. To update the online report, include the changed files in `docs/` in a reviewed pull request and merge it into `main`. After GitHub Pages finishes publishing, check the [published report](https://ubc-mds-2026-27.github.io/predicting-student-outcomes-at-enrollment/). Generated analysis files outside `docs/` should not be added to Git.

### 7. Run the automated tests

Run the test suite from the repository root inside the same container:

```sh
docker compose run --rm analysis-env uv run python -m pytest -v
```

The environment includes pytest, pinned in `pyproject.toml` and recorded in `uv.lock`. Tests are stored in `tests/`, and reusable analysis functions are stored in `src/`. Using `python -m pytest` from the repository root makes the project modules available for import.

The EDA tests use small offline fixtures in `tests/fixtures/eda/`, so they do not require downloading the full dataset or running the analysis first. They cover ordinary inputs, edge cases, invalid inputs, saved tables and figures, and the command-line entry point. The expected fixture tables are committed test data. Confirm that pytest discovers tests and that all tests pass; a message saying that no tests ran is not a successful check.

### 8. Rebuild from scratch

To remove the generated analysis files and then rebuild them, run these commands in order:

```sh
docker compose run --rm analysis-env make clean
docker compose run --rm analysis-env make all
```

The current `clean` target removes `data/raw/data.csv`, both split CSVs in `data/processed/`, CSV and PNG outputs in `results/`, and the generated HTML and PDF in `reports/`. It preserves `docs/`, which contains the report served by GitHub Pages. Keep only generated analysis CSVs and PNGs in `results/`, because the cleanup command removes files matching those extensions there. Rebuilding after cleanup downloads the raw data again and replaces the published copy when rendering succeeds.

### Check reproducibility before submission

Follow these instructions from a fresh clone on both Windows and macOS using the same project commit and pinned Docker image. Run `make all`, then repeat it without changing any inputs and check that no analysis or rendering steps are repeated. Run the test suite, exercise the cleanup and rebuild commands above, and confirm that `docs/` survives cleanup.

In a disposable test checkout, delete one generated result file and run `make all` again to check that Make restores it. Compare the rendered report with the final outputs and the report published on GitHub Pages. Record the operating system, commit SHA, Docker image tag, commands, and results in the relevant GitHub issue. These checks must be completed on the final version before submission.

For container development, dependency updates, and the review workflow, see [CONTRIBUTING.md](CONTRIBUTING.md).

## Dependencies

Install [Docker Desktop](https://www.docker.com/products/docker-desktop/) to run the analysis in a container, as described in Step 1 above.

The repository’s [Dockerfile](Dockerfile) builds the image with Quarto, uv, Python, and the Python packages listed in [pyproject.toml](pyproject.toml). The [uv.lock](uv.lock) file records the exact package versions.

## Dataset

Realinho, V., Vieira Martins, M., Machado, J., & Baptista, L. (2021). *Predict Students’ Dropout and Academic Success* [Dataset]. UCI Machine Learning Repository. [DOI 10.24432/C5MC89](https://doi.org/10.24432/C5MC89).

The original data contain 4,424 student records across 17 undergraduate programs at the Polytechnic Institute of Portalegre in Portugal. We randomly assigned 3,539 students to the training set and 885 to the test set, preserving the proportions of the three outcomes. We removed 12 first- and second-semester columns from both files because those observations occur after enrollment, and trimmed whitespace from column names. The source data and these derived files are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## AI use

During Milestone 4, we used AI to help generate ideas for making the EDA section more readable by dividing it into smaller sections. The prepared EDA refactor was tested in the pinned Docker image, and its six CSVs and five PNGs were compared with the original outputs on the same training data. All eleven files were byte-for-byte identical in that comparison. AI was also used for providing guidance for solutions to issues identified in the peer review when potential solutions had been ideated by the team. This includes suggesting approaches, example code and written work to improve upon. Contributors remain responsible for reviewing the code, running the documented checks in their own checkout, and explaining their changes.

During Milestone 3, our team used AI tools to support script development, troubleshoot errors, and improve documentation. AI assistance included suggestions for moving existing analysis into command-line scripts, saving outputs, and documenting the workflow. Contributors made sure to understand and verify all AI-assisted work through code review, execution, and inspection of results. Team members make the analytical decisions and review and merge changes.

Our team decided which predictors to include, how to interpret the results, and which suggested changes to keep. Team members opened the issues and pull requests, reviewed one another’s changes, and made the merge decisions. Our [AI instructions](AGENT.md) describe the tutoring approach we adopted, and our [contributor policy](CONTRIBUTING.md#ai-use-policy) explains how contributors disclose and verify AI-assisted work.

Examples of questions we discussed with AI included:

- Why should we exclude semester performance when predicting outcomes at enrollment?
- What is causing the Matplotlib deprecation warning in the age and admission-grade boxplots?

## Licenses

The analysis code uses the MIT License. The report text and figures use Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0). Both full license texts are in [LICENSE.md](LICENSE.md).
