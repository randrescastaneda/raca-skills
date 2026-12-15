#!/usr/bin/env bash
# Lints the R code.
Rscript -e 'lintr::lint_dir("R")'
