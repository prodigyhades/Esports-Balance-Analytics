import pytest
import pandas as pd
import os

def test_master_table_exists():
    assert os.path.exists('data/processed/master_rounds_table.parquet')

def test_master_table_schema():
    df = pd.read_parquet('data/processed/master_rounds_table.parquet')
    expected_cols = [
        'Tournament', 'Match Name', 'Map', 'Round Number', 
        'winner_team', 'loser_team', 
        'winner_side', 'loser_side',
        'winner_agents', 'loser_agents'
    ]
    for col in expected_cols:
        assert col in df.columns, f"Missing column: {col}"

def test_sides_valid():
    df = pd.read_parquet('data/processed/master_rounds_table.parquet')
    # Check that we have valid sides (Attack/Defend) for at least some rows
    valid_sides = df[df['winner_side'].isin(['Attack', 'Defend'])]
    assert len(valid_sides) > 0, "No valid sides inferred"
    
    # Check consistency
    # winner_side should not equal loser_side (unless Unknown)
    consistent = df[df['winner_side'] != df['loser_side']]
    # We expect most rows to be consistent
    assert len(consistent) / len(df) > 0.9

def test_agents_list():
    df = pd.read_parquet('data/processed/master_rounds_table.parquet')
    # Check that agents are lists (or arrays) and have length 5 (usually)
    # Note: In parquet, list might be numpy array
    sample_agents = df['winner_agents'].iloc[0]
    assert len(sample_agents) > 0
