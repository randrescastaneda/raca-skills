---
tags: [raca-process-review]
max_turns: 80
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, Agent]
---

/raca-process-review

This is a test run of the skill. Put the review folder in a new temporary folder made with `mktemp -d`. Take the roadmap in README.md as confirmed. Stop after Step 5: apply nothing and install nothing. End by printing the whole report.md.

Input files: .gitignore, AGENTS.md, README.md, run.R, R/clean.R, R/poverty.R, tests/run.R, data/raw/survey.csv
