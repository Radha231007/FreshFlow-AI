
import pandas as pd
from pathlib import Path

# Locate the agricultural dataset
project_folder = Path(__file__).parent

file_path = project_folder / "data" / "raw" / "market_prices.csv"

# Read the CSV dataset
df = pd.read_csv(file_path)

# Display dataset information
print("\n===== FRESHFLOW AI =====")

print("\nDataset successfully loaded!")

print("\nTotal Rows and Columns:")
print(df.shape)

print("\nColumn Names:")
print(df.columns.tolist())

print("\nFirst 5 Records:")
print(df.head())

print("\nDataset Information:")
df.info()


# Step 7: Data Quality Analysis

print("\n===== DATA QUALITY REPORT =====")

# Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Check duplicate records
print("\nDuplicate Records:")
print(df.duplicated().sum())

# Count unique states
print("\nNumber of States:")
print(df["State"].nunique())

# Display available states
print("\nAvailable States:")
print(df["State"].unique())

# Count unique commodities
print("\nNumber of Commodities:")
print(df["Commodity"].nunique())

# Display sample dates
print("\nSample Arrival Dates:")
print(df["Arrival_Date"].head(10))

