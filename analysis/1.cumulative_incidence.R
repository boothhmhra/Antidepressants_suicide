# Load dataset
data <- read.csv("output/dataset.csv")

# Calculate numerator and denominator
numerator <- sum(data$suicide_death == TRUE, na.rm = TRUE)
denominator <- nrow(data)

# Calculate risk and exact 95% Clopper-Pearson CI
result <- binom.test(
  x = numerator,
  n = denominator,
  conf.level = 0.95
)

# Create results table
results <- data.frame(
  numerator = numerator,
  denominator = denominator,
  risk = result$estimate,
  lower_95_CI = result$conf.int[1],
  upper_95_CI = result$conf.int[2]
)

# Convert risk and confidence intervals to percentages
results$risk_percent <- results$risk * 100
results$lower_95_CI_percent <- results$lower_95_CI * 100
results$upper_95_CI_percent <- results$upper_95_CI * 100

# Display results
print(results)

# Export results
write.csv(results, "output/suicide_risk_results.csv", row.names = FALSE)