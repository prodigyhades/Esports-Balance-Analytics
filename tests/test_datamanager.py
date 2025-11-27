import pytest
import os
import pandas as pd
from src.datamanager import DataManager

def test_datamanager_flow():
    dm = DataManager()
    dm.load_raw_data()
    df = dm.build_master_table(output_filename='test_master_table.parquet')
    
    assert not df.empty
    assert 'winner_team' in df.columns
    assert os.path.exists('data/processed/test_master_table.parquet')
    
    # Clean up
    if os.path.exists('data/processed/test_master_table.parquet'):
        os.remove('data/processed/test_master_table.parquet')
