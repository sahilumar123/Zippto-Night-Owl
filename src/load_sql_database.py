import pandas as pd
import json
from pathlib import Path
from sqlalchemy import create_engine

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"

database_path = DATA_PROCESSED / "zippto.db"
engine = create_engine(f"sqlite:///{database_path}")

# Load all required datasets
tables = {
    "orders": DATA_PROCESSED / "orders_clean.csv",
    "raw_orders": DATA_RAW / "orders.csv",
    "customers": DATA_RAW / "customers.csv",
    "experiment_assignment": DATA_RAW / "experiment_assignment.csv",
    "rider_costs": DATA_RAW / "cost_rider_by_hour.csv",
    "stores": DATA_RAW / "stores.csv"
}

for table_name, file_path in tables.items():
    df = pd.read_csv(file_path)

    df.to_sql(
        table_name,
        engine,
        if_exists="replace",
        index=False
    )

    print(f"{table_name}: {len(df)} rows loaded")

print("\nAll SQL tables loaded successfully!")