# Preparation steps, run in order by run.R.
step_weights <- function(d) {
  d$weight <- d$weight / mean(d$weight)
  d
}

step_regions <- function(d) {
  d$region <- toupper(d$region)
  d
}
