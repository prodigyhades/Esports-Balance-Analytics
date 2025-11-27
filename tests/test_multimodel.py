import pytest
import pandas as pd
from src.modeling import train_candidate_models

def test_multimodel_pipeline():
    # Run the pipeline
    top_models, metrics, feats, df = train_candidate_models()
    
    # Check returns
    assert isinstance(top_models, dict)
    assert len(top_models) == 3
    
    assert isinstance(metrics, pd.DataFrame)
    assert 'Model' in metrics.columns
    assert 'Accuracy' in metrics.columns
    
    assert isinstance(feats, list)
    assert len(feats) > 0
    
    assert isinstance(df, pd.DataFrame)
    assert not df.empty

def test_metrics_validity():
    top_models, metrics, feats, df = train_candidate_models()
    
    # Check accuracy range
    assert metrics['Accuracy'].min() >= 0.0
    assert metrics['Accuracy'].max() <= 1.0
    
    # Check that we have at least 3 rows (since we train 4 and select 3, wait, metrics df has ALL candidates? 
    # The code says: "metrics = results_df". results_df has ALL candidates.
    # "top_models" has only top 3.
    # Let's check metrics has 4 rows (LogReg, RF, XGB, GBM).
    assert len(metrics) == 4
