# First version of the cleaning step, before R/clean.R.
clean_survey_v1 <- function(path = "data/raw/survey.csv") {
  d <- read.csv(path)
  d <- d[!is.na(d$income), ]
  d$income[d$income < 0] <- 0
  d <- d[d$weight > 0, ]
  keep <- c("id", "region", "income", "weight")
  d <- d[, keep]
  rownames(d) <- NULL
  message("Rows kept: ", nrow(d))
  d
}

check_survey_v1 <- function(d) {
  stopifnot(all(c("id", "region", "income", "weight") %in% names(d)))
  stopifnot(all(d$weight > 0))
  invisible(TRUE)
}
