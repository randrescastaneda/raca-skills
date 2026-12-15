# Weighted share of people below the poverty line.
poverty_rate <- function(d, line = 2.15) {
  sum(d$weight[d$income < line]) / sum(d$weight)
}
