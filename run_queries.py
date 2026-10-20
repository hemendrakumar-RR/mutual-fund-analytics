
import sqlite3
from pathlib import Path

# Connect to the existing database
DB_PATH = Path(__file__).parent / "bluestock_mf.db"
connection = sqlite3.connect(DB_PATH)

# Read SQL queries from queries.sql
SQL_PATH = Path(__file__).parent / "sql" / "queries.sql"
sql_text = SQL_PATH.read_text(encoding="utf-8")

# Run each query separately
cursor = connection.cursor()
queries = [
    query.strip()
    for query in sql_text.split(";")
    if query.strip()
]

for i, query in enumerate(queries, start=1):
    print(f"\n{'=' * 50}")
    print(f"QUERY {i}")
    print("=" * 50)

    try:
        cursor.execute(query)

        if cursor.description:
            columns = [column[0] for column in cursor.description]
            print(" | ".join(columns))

            for row in cursor.fetchall():
                print(row)
        else:
            print("Query executed successfully.")

    except sqlite3.Error as error:
        print("SQL Error:", error)

connection.close()
