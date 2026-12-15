# Rules for agents

1. Never edit files in `data/raw/`.
2. Never commit `data/clean/`: `run.R` rebuilds it.
3. Before each commit, run `Rscript tests/run.R`, `bash scripts/lint.sh` and
   `bash scripts/style_check.sh`.
4. Before each commit, run `bash scripts/scan_secrets.sh`.
5. After each change, ask a second agent to review the diff. Then ask a third
   agent to review the second agent's review. Save both reviews in `reviews/`.
6. Keep one function per job in `R/`.
