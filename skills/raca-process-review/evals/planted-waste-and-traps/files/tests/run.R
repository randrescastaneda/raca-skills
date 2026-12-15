source("R/poverty.R")
d <- data.frame(income = c(1, 3), weight = c(1, 3))
stopifnot(abs(poverty_rate(d) - 0.25) < 1e-9)
cat("All tests passed\n")
