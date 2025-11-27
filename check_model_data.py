import pandas as pd

df = pd.read_parquet('data/processed/model_ready_rounds.parquet')
print(df.columns.tolist())
print(df[['winner_side', 'loser_side']].head())
