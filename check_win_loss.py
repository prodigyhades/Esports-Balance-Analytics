import duckdb
import pandas as pd

con = duckdb.connect(database=':memory:')
con.execute("CREATE TABLE win_loss AS SELECT * FROM read_csv_auto('data/raw/win_loss_methods_round_number.csv')")

# Check duplicates per round
query = """
SELECT "Match Name", "Map", "Round Number", COUNT(*) as cnt
FROM win_loss
GROUP BY 1, 2, 3
HAVING cnt > 1
LIMIT 5
"""
print("Duplicates check (rows per round):")
print(con.execute(query).df())

# Check columns again
print("\nColumns:")
print(con.execute("DESCRIBE win_loss").df())

# Check unique values in Method
print("\nMethods:")
print(con.execute("SELECT DISTINCT Method FROM win_loss").df())

# Check unique values in Outcome
print("\nOutcomes:")
print(con.execute("SELECT DISTINCT Outcome FROM win_loss").df())
