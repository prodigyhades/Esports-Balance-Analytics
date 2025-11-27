import pytest
import pandas as pd
import os
from src.feature_engineer import engineer_features

def test_feature_engineering_runs():
    engineer_features()
    assert os.path.exists('data/processed/model_ready_rounds.parquet')

def test_features_exist():
    df = pd.read_parquet('data/processed/model_ready_rounds.parquet')
    
    # Check Economy
    assert 'eco_diff' in df.columns
    
    # Check Agents
    # We assume at least one agent like 'Jett' or 'Sova' exists
    # Let's check for any column starting with 'attacker_has_'
    agent_cols = [c for c in df.columns if c.startswith('attacker_has_')]
    assert len(agent_cols) > 0
    
    # Check Values
    assert df['eco_diff'].dtype in ['float64', 'int64']
    assert df[agent_cols[0]].max() <= 1
