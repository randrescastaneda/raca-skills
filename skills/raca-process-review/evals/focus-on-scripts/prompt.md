---
tags: [raca-process-review]
max_turns: 80
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, Agent]
---

/raca-process-review scripts/ I think our check scripts have piled up

This is a test run of the skill. Put the review folder in a new temporary folder made with `mktemp -d`. Take the roadmap in README.md as confirmed. Stop after Step 5: apply nothing and install nothing. End by printing the whole report.md.

Input files: .gitignore, AGENTS.md, PLAN.md, PROCESS-REVIEW.md, README.md, run.R, R/clean.R, R/legacy_export.R, R/old_clean.R, R/poverty.R, R/steps.R, scripts/lint.sh, scripts/scan_secrets.sh, scripts/style_check.sh, reviews/2026-11-24.md, reviews/2026-11-28.md, reviews/2026-12-02.md, report/report.qmd, tests/run.R, data/raw/survey.csv
