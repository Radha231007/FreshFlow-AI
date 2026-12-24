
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
run_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

report = pd.DataFrame({
    "run_timestamp": [run_timestamp] * 7,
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

# Save latest quality report
report_path = os.path.join(
    report_folder,
    "data_quality_report.csv"
)

report.to_csv(report_path, index=False)

# Save historical quality report
historical_folder = "data/historical_quality_reports"
os.makedirs(historical_folder, exist_ok=True)

historical_path = os.path.join(
    historical_folder,
    "historical_data_quality.csv"
)

report.to_csv(
    historical_path,
    mode="a",
    header=not os.path.exists(historical_path),
    index=False
)

print("\nLatest quality report saved!")
print("Historical quality report updated!")
print("Historical report location:", historical_path)