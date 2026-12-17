
import pandas as pd
from pathlib import Path

# Find the project folder
project_folder = Path(__file__).parent

# Read the raw dataset
input_file = project_folder / "data" / "raw" / "market_prices.csv"

df = pd.read_csv(input_file)

print("===== FRESHFLOW AI DATA CLEANING =====")
print("Original dataset shape:", df.shape)

# 1. Standardize column names
df.columns = (
    df.columns
    .str.replace("_x0020_", "_", regex=False)
    .str.lower()
    .str.strip()
)

# 2. Remove extra spaces from text columns
text_columns = df.select_dtypes(include="object").columns

for column in text_columns:
    df[column] = df[column].str.strip()

# 3. Convert arrival date into date format
df["arrival_date"] = pd.to_datetime(
    df["arrival_date"],
    dayfirst=True,
    errors="coerce"
)

# 4. Convert price columns into numeric values
price_columns = ["min_price", "max_price", "modal_price"]

for column in price_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

# 5. Check price consistency
invalid_prices = (
    (df["min_price"] > df["modal_price"]) |
    (df["modal_price"] > df["max_price"])
)

print("\nInvalid price records:", invalid_prices.sum())

# 6. Save the cleaned dataset
output_folder = project_folder / "data" / "processed"
output_folder.mkdir(parents=True, exist_ok=True)

output_file = output_folder / "cleaned_market_prices.csv"

df.to_csv(output_file, index=False)

print("\nCleaning completed!")
print("Cleaned dataset shape:", df.shape)
print("Saved to:", output_file)
