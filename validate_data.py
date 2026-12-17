
import pandas as pd
from pathlib import Path

project_folder = Path(__file__).parent

file_path = (
    project_folder
    / "data"
    / "processed"
    / "cleaned_market_prices.csv"
)

df = pd.read_csv(file_path, parse_dates=["arrival_date"])

print("===== FRESHFLOW AI VALIDATION =====")

print("\nDataset Shape:")
print(df.shape)

print("\nMissing Values:")
print(df.isnull().sum())

print("\nDuplicate Records:")
print(df.duplicated().sum())

print("\nColumn Names:")
print(df.columns.tolist())

print("\nData Types:")
print(df.dtypes)

print("\nValidation Completed!")
