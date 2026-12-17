import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL
import os

# Locate project folder
project_folder = Path(__file__).parent

# Load database credentials
load_dotenv(project_folder / ".env")

# Read database settings
db_user = os.getenv("DB_USER")
db_password = os.getenv("DB_PASSWORD")
db_host = os.getenv("DB_HOST")
db_port = os.getenv("DB_PORT")
db_name = os.getenv("DB_NAME")

# Create database connection
connection_url = URL.create(
    drivername="postgresql+psycopg2",
    username=db_user,
    password=db_password,
    host=db_host,
    port=int(db_port),
    database=db_name
)

engine = create_engine(connection_url)

print("===== FRESHFLOW AI MARKET INSIGHTS =====")

# Read market data from PostgreSQL
query = """
SELECT
    commodity,
    ROUND(AVG(modal_price), 2) AS average_modal_price,
    COUNT(*) AS market_records
FROM market_prices
WHERE LOWER(state) = 'tamil nadu'
GROUP BY commodity
ORDER BY average_modal_price DESC
LIMIT 10;
"""

df = pd.read_sql(query, engine)

print("\nTop 10 Commodities in Tamil Nadu:")
print(df.to_string(index=False))
# Save market insights report
output_folder = project_folder / "data" / "processed"
output_folder.mkdir(parents=True, exist_ok=True)

output_file = output_folder / "tamil_nadu_market_insights.csv"

df.to_csv(output_file, index=False)

print("\nReport saved successfully!")
print("Saved location:", output_file)
# Overall agricultural market data summary

summary_query = """
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT state) AS total_states,
    COUNT(DISTINCT district) AS total_districts,
    COUNT(DISTINCT market) AS total_markets,
    COUNT(DISTINCT commodity) AS total_commodities,
    ROUND(AVG(modal_price), 2) AS overall_average_modal_price
FROM market_prices;
"""

summary_df = pd.read_sql(summary_query, engine)

print("\n===== FRESHFLOW AI DATA SUMMARY =====")
print(summary_df.to_string(index=False))

# Save summary report
summary_output = output_folder / "overall_market_summary.csv"

summary_df.to_csv(summary_output, index=False)

print("\nOverall summary saved successfully!")
print("Saved location:", summary_output)

engine.dispose()

# District-wise market analysis

district_query = """
SELECT
    district,
    COUNT(*) AS total_market_records,
    COUNT(DISTINCT market) AS number_of_markets
FROM market_prices
WHERE LOWER(state) = 'tamil nadu'
GROUP BY district
ORDER BY total_market_records DESC;
"""

district_df = pd.read_sql(district_query, engine)

print("\n===== DISTRICT-WISE MARKET ANALYSIS =====")
print(district_df.to_string(index=False))

# Save district-wise report
district_output = output_folder / "district_market_insights.csv"

district_df.to_csv(district_output, index=False)

print("\nDistrict report saved successfully!")
print("Saved location:", district_output)