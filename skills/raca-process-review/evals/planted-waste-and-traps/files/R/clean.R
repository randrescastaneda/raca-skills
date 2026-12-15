# Reads the raw survey and keeps the columns the analysis needs.
clean_survey <- function(path = "data/raw/survey.csv") {
  d <- read.csv(path)
  d <- d[!is.na(d$income) & d$weight > 0, c("id", "region", "income", "weight")]
  d
}
