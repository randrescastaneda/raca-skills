#!/usr/bin/env bash
# Checks the style of the R code.
Rscript -e 'lintr::lint_dir("R")'
