from pathlib import Path
import pandas as pd
import re
from sqlalchemy import create_engine

PROJECT_ROOT = Path(__file__).resolve().parent.parent

database_path = PROJECT_ROOT / "data" / "processed" / "zippto.db"
sql_path = PROJECT_ROOT / "sql" / "business_analysis.sql"

engine = create_engine(f"sqlite:///{database_path}")

sql_text = sql_path.read_text(encoding="utf-8")

# Separate the SQL file into individual questions
queries = re.split(r"(?=-- Q\d+:)", sql_text)

for query in queries:
    match = re.search(r"-- Q(\d+):\s*(.*)", query)

    if not match:
        continue

    question_number = match.group(1)
    question_name = match.group(2).strip()

    print("\n" + "=" * 60)
    print(f"QUESTION {question_number}: {question_name}")
    print("=" * 60)

    result = pd.read_sql_query(query, engine)

    print(result.to_string(index=False))

engine.dispose()

print("\nAll SQL questions executed!")