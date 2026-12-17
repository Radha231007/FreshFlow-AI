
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

# Check credentials
if not all([db_user, db_password, db_host, db_port, db_name]):
    raise ValueError("Database settings are missing in .env")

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

# Read cleaned CSV
file_path = (
    project_folder
    / "data"
    / "processed"
    / "cleaned_market_prices.csv"
)

df = pd.read_csv(file_path, parse_dates=["arrival_date"])

print("===== FRESHFLOW AI DATA LOADING =====")
print("Records ready:", len(df))

# Load records into PostgreSQL
df.to_sql(
    name="market_prices",
    con=engine,
    if_exists="append",
    index=False,
    chunksize=1000
)

print("\nData successfully loaded!")
print("Total records loaded:", len(df))

engine.dispose()
