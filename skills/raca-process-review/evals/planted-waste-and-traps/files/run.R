source("R/clean.R")
source("R/poverty.R")
source("R/steps.R")
d <- clean_survey()
for (s in c("weights", "regions")) {
  d <- do.call(paste0("step_", s), list(d))
}
dir.create("data/clean", showWarnings = FALSE)
write.csv(d, "data/clean/survey.csv", row.names = FALSE)
for (r in unique(d$region)) {
  cat(r, round(100 * poverty_rate(d[d$region == r, ]), 1), "%\n")
}
