# Writes the yearly table in the format the statistics office expects.
export_for_office <- function(d, path = "office_table.csv") {
  out <- aggregate(income ~ region, data = d, FUN = mean)
  names(out) <- c("REGION", "MEAN_INCOME")
  write.csv(out, path, row.names = FALSE)
}
