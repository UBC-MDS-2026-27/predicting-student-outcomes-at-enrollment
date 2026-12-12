# Makefile for predicting student outcomes at enrollment study.
#
# Run it inside the container, from the root of this repository:
#     docker compose run --rm analysis-env make all

.PHONY : all clean publish

# Run the whole analysis and publish
all : publish

# Download the data from UCI
data/raw/data.csv : scripts/download_data.py src/extract_csv_from_zip.py
	uv run python scripts/download_data.py \
		--url https://archive.ics.uci.edu/static/public/697/predict+students+dropout+and+academic+success.zip \
		--output data/raw/data.csv

# Validate the raw data, and create the train and test set (split)
data/processed/train.csv data/processed/test.csv &: data/raw/data.csv \
    scripts/prepare_data.py src/split_enrollment.py
	uv run python scripts/prepare_data.py \
		--input data/raw/data.csv \
		--output-dir data/processed \
		--seed 522

# Create the EDA tables and figures together from the training set.
results/eda_outcomes.png \
results/eda_entry_boxplots.png \
results/eda_application_routes.png \
results/eda_programs.png \
results/eda_training_profile.csv \
results/eda_outcome_summary.csv \
results/eda_entry_summary.csv \
results/eda_entry_distribution.csv \
results/eda_application_routes.csv \
results/eda_program_summary.csv \
results/eda_financial_summary.csv &: data/processed/train.csv scripts/eda.py \
    src/summarize_outcomes.py $(wildcard src/eda_*.py)
	uv run python scripts/eda.py \
		--input data/processed/train.csv \
		--output-dir results

# Fit and evaluate the models and save their outputs together.
results/model_confusion_matrix.png \
results/model_confusion_counts.csv \
results/model_tuning.csv \
results/model_cv_scores.csv \
results/model_test_scores.csv \
results/model_outreach_capacity.csv \
results/model_per_class.csv &: data/processed/train.csv \
    data/processed/test.csv scripts/model_outcomes.py src/check_outcome_shares.py
	uv run python scripts/model_outcomes.py \
		--train data/processed/train.csv \
		--test data/processed/test.csv \
		--output-dir results \
		--seed 522

# Render the report after all analysis outputs are available.
reports/student-academic-outcomes.html reports/student-academic-outcomes.pdf &: reports/student-academic-outcomes.qmd \
_quarto.yml reports/references.bib \
results/eda_outcomes.png \
results/eda_entry_boxplots.png \
results/eda_application_routes.png \
results/eda_programs.png \
results/eda_training_profile.csv \
results/eda_outcome_summary.csv \
results/eda_entry_summary.csv \
results/eda_entry_distribution.csv \
results/eda_application_routes.csv \
results/eda_program_summary.csv \
results/eda_financial_summary.csv \
results/model_confusion_matrix.png \
results/model_confusion_counts.csv \
results/model_tuning.csv \
results/model_cv_scores.csv \
results/model_test_scores.csv \
results/model_per_class.csv \
results/model_outreach_capacity.csv
	uv run quarto render reports/student-academic-outcomes.qmd --to all

# Copy the report to docs/ for GitHub pages to publish the report from
publish : docs/index.html docs/student-academic-outcomes.pdf

docs/index.html : reports/student-academic-outcomes.html
	mkdir -p docs
	cp reports/student-academic-outcomes.html docs/index.html
	touch docs/.nojekyll

docs/student-academic-outcomes.pdf : reports/student-academic-outcomes.pdf
	mkdir -p docs
	cp $< $@

# Delete everything the pipeline made, but keep docs/. `make all` will then start from scratch.
clean :
	rm -f data/raw/data.csv data/processed/train.csv data/processed/test.csv
	rm -f results/*.csv results/*.png reports/student-academic-outcomes.html reports/student-academic-outcomes.pdf


# adapted from https://github.com/UBC-MDS/DSCI_522_project-template-breast-cancer-predictor/blob/3.0.0/Makefile
