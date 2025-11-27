import duckdb

con = duckdb.connect(database=':memory:')
con.execute("CREATE TABLE kills AS SELECT * FROM read_csv_auto('data/raw/rounds_kills.csv')")

print("Rounds Kills Sample:")
print(con.execute("SELECT * FROM kills LIMIT 5").df())

print("\nUnique Sides:")
# The schema output earlier showed 'Side' column in rounds_kills? 
# Wait, looking back at Step 47 output for rounds_kills:
# 0 Tournament, 1 Stage, ... 12 Kill Type.
# It did NOT show 'Side' in the column list in Step 47.
# But Step 53 output for eco_rounds showed 'Side' in the text above it?
# "--- eco_rounds --- Side VARCHAR" - wait, that looked like a glitch in the output or I misread.
# Let's double check columns of rounds_kills carefully.
print(con.execute("DESCRIBE kills").df())
