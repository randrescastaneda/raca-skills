# Poverty rates from the household survey

Goal: estimate national poverty rates from the 2025 household survey.

## Roadmap

- Phase 1, done: clean the survey (`R/clean.R`).
- Phase 2, done: poverty rates by region (`R/poverty.R`, `R/steps.R`).
- Phase 3, current: a short report (`report/report.qmd`).

## Rules

- Never edit files in `data/raw/`.
- Commit the files in `data/clean/` so that others can use them.
- Keep one function per job in `R/`.

## Run

    Rscript run.R
    Rscript tests/run.R
