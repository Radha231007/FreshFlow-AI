
import pandas as pd
import os
from datetime import datetime

print("\n===== FRESHFLOW AI DATA QUALITY MONITOR =====")

# File paths
input_file = "data/processed/cleaned_market_prices.csv"
report_folder = "data/quality_reports"

# Create report folder if needed
os.makedirs(report_folder, exist_ok=True)

# Load cleaned dataset
df = pd.read_csv(input_file)

print("\nDataset loaded successfully!")
print("Total records:", len(df))

# Data quality checks
missing_values = df.isnull().sum().sum()
duplicate_records = df.duplicated().sum()

invalid_min_price = (df["min_price"] < 0).sum()
invalid_max_price = (df["max_price"] < 0).sum()
invalid_modal_price = (df["modal_price"] < 0).sum()

invalid_price_range = (
    (df["min_price"] > df["max_price"])
).sum()

invalid_modal_range = (
    (df["modal_price"] < df["min_price"]) |
    (df["modal_price"] > df["max_price"])
).sum()

# Display results
print("\n===== DATA QUALITY RESULTS =====")

print("Missing values:", missing_values)
print("Duplicate records:", duplicate_records)
print("Negative minimum prices:", invalid_min_price)
print("Negative maximum prices:", invalid_max_price)
print("Negative modal prices:", invalid_modal_price)
print("Invalid minimum/maximum price ranges:", invalid_price_range)
print("Invalid modal price ranges:", invalid_modal_range)

# Create report
report = pd.DataFrame({
    "quality_check": [
        "Missing Values",
        "Duplicate Records",
        "Negative Minimum Prices",
        "Negative Maximum Prices",
        "Negative Modal Prices",
        "Invalid Min-Max Price Ranges",
        "Invalid Modal Price Ranges"
    ],
    "issue_count": [
        missing_values,
        duplicate_records,
        invalid_min_price,
        invalid_max_price,
        invalid_modal_price,
        invalid_price_range,
        invalid_modal_range
    ]
})

# Save report
report_path = os.path.join(
    report_folder,
    "data_quality_report.csv"
)

report.to_csv(report_path, index=False)

print("\nQuality report saved successfully!")
print("Report location:", report_path)

print("\n===== DATA QUALITY MONITOR COMPLETED =====")
