import pandas as pd

df = pd.read_parquet('data/processed/master_rounds_table.parquet')
print("Tournaments:")
print(df['Tournament'].unique())
print("\nStages:")
print(df['Stage'].unique())
