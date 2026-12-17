
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, MetaData, Table
from sqlalchemy.dialects.postgresql import insert
import os

# 1. Locate project folder
project_folder = Path(__file__).parent

# 2. Load database credentials
load_dotenv(project_folder / ".env")

db_user = os.getenv("DB_USER")
db_password = os.getenv("DB_PASSWORD")
db_host = os.getenv("DB_HOST")
db_port = os.getenv("DB_PORT")
db_name = os.getenv("DB_NAME")

if not all([db_user, db_password, db_host, db_port, db_name]):
    raise ValueError("Database settings are missing in .env")

# 3. Create database connection
connection_url = URL.create(
    drivername="postgresql+psycopg2",
    username=db_user,
    password=db_password,
    host=db_host,
    port=int(db_port),
    database=db_name
)

engine = create_engine(connection_url)

try:
    # 4. Read cleaned CSV
    file_path = (
        project_folder
        / "data"
        / "processed"
        / "cleaned_market_prices.csv"
    )

    df = pd.read_csv(file_path, parse_dates=["arrival_date"])

    print("===== FRESHFLOW AI SAFE DATA LOADING =====")
    print("Records read from CSV:", len(df))

    # 5. Convert data into records
    records = df.to_dict(orient="records")

    # 6. Read the existing PostgreSQL table structure
    metadata = MetaData()
    market_prices = Table(
        "market_prices",
        metadata,
        autoload_with=engine
    )

    # 7. Insert records in batches
    batch_size = 1000
    total_inserted = 0

    with engine.begin() as connection:
        for start in range(0, len(records), batch_size):
            batch = records[start:start + batch_size]

            statement = insert(market_prices).values(batch)

            statement = statement.on_conflict_do_nothing(
                constraint="unique_market_record"
            )

            result = connection.execute(statement)
            total_inserted += result.rowcount

    print("\nData loading completed!")
    print("New records inserted:", total_inserted)
    print("Existing records skipped:", len(records) - total_inserted)

finally:
    engine.dispose()
