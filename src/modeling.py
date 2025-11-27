import pandas as pd
import numpy as np
import pickle
import os
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from scipy.stats import ttest_ind
from src.config import MODEL_READY_DATA_PATH, SAVED_MODELS_PATH, TOURNEY_DATES, MAWI_SCORES_PATH

def train_candidate_models(data_path=MODEL_READY_DATA_PATH):
    print(f"Loading {data_path}...")
    try:
        df = pd.read_parquet(data_path)
    except FileNotFoundError:
        print(f"Error: {data_path} not found. Please run feature_engineer.py first.")
        return {}, pd.DataFrame(), [], None

    # Target
    if 'winner_side' not in df.columns:
         # Fallback or error if data isn't ready
         print("Column 'winner_side' not found.")
         return {}, pd.DataFrame(), [], df

    df['attacker_win'] = (df['winner_side'] == 'Attack').astype(int)
    
    # Features
    feature_cols = ['eco_diff'] + [c for c in df.columns if c.startswith('attacker_has_') or c.startswith('defender_has_')]
    X = df[feature_cols]
    y = df['attacker_win']
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Define Candidates
    candidates = {
        'Logistic Regression': LogisticRegression(max_iter=1000),
        'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
        'XGBoost': XGBClassifier(use_label_encoder=False, eval_metric='logloss', random_state=42),
        'Gradient Boosting': GradientBoostingClassifier(random_state=42)
    }
    
    results = []
    trained_models = {}
    
    print("Training candidates...")
    for name, model in candidates.items():
        print(f"Training {name}...")
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred)
        rec = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        
        results.append({
            'Model': name,
            'Accuracy': acc,
            'Precision': prec,
            'Recall': rec,
            'F1 Score': f1
        })
        trained_models[name] = model
        
    # Select Top 3
    results_df = pd.DataFrame(results).sort_values(by='Accuracy', ascending=False)
    top_3_names = results_df.head(3)['Model'].tolist()
    
    top_models = {name: trained_models[name] for name in top_3_names}
    
    print("Top 3 Models Selected:")
    print(results_df.head(3))
    
    return top_models, results_df, feature_cols, df

def save_models(models, metrics_df, feature_cols, path=SAVED_MODELS_PATH):
    print(f"Saving models to {path}...")
    data = {
        'models': models,
        'metrics': metrics_df,
        'features': feature_cols
    }
    with open(path, 'wb') as f:
        pickle.dump(data, f)
    print("Models saved.")

def load_models(path=SAVED_MODELS_PATH):
    print(f"Loading models from {path}...")
    try:
        with open(path, 'rb') as f:
            data = pickle.load(f)
        return data['models'], data['metrics'], data['features']
    except FileNotFoundError:
        print("No saved models found.")
        return None, None, None

def analyze_patch_impact(df, agent_name, patch_date_str):
    # Map tournaments to dates using config
    df['match_date'] = df['Tournament'].map(TOURNEY_DATES)
    df['match_date'] = pd.to_datetime(df['match_date'])
    patch_date = pd.to_datetime(patch_date_str)
    
    # Filter rounds
    col_name = f'attacker_has_{agent_name}'
    if col_name not in df.columns:
        print(f"Agent {agent_name} not found in columns.")
        return None
        
    agent_rounds = df[df[col_name] == 1].copy()
    
    before = agent_rounds[agent_rounds['match_date'] < patch_date]
    after = agent_rounds[agent_rounds['match_date'] >= patch_date]
    
    if len(before) == 0 or len(after) == 0:
        print("Insufficient data for pre/post comparison.")
        return None
        
    wr_before = before['attacker_win'].mean()
    wr_after = after['attacker_win'].mean()
    
    # t-test
    if len(before) > 1 and len(after) > 1:
        t_stat, p_val = ttest_ind(before['attacker_win'], after['attacker_win'])
    else:
        p_val = 1.0
    
    return {
        'agent': agent_name,
        'wr_before': wr_before,
        'wr_after': wr_after,
        'p_value': p_val,
        'n_before': len(before),
        'n_after': len(after)
    }

def get_model_importance(model, feature_names):
    if hasattr(model, 'coef_'):
        # Logistic Regression
        return pd.DataFrame({
            'Feature': feature_names,
            'Importance': model.coef_[0]
        })
    elif hasattr(model, 'feature_importances_'):
        # Tree models
        return pd.DataFrame({
            'Feature': feature_names,
            'Importance': model.feature_importances_
        })
    else:
        return pd.DataFrame({'Feature': feature_names, 'Importance': 0})

def extract_and_save_mawi(model, feature_cols, output_path=MAWI_SCORES_PATH):
    """
    Extracts model coefficients/importance, normalizes them into a MAWI Score (Model-Adjusted Win Impact),
    and saves to JSON.
    """
    import json
    
    imp_df = get_model_importance(model, feature_cols)
    
    # Filter for Agents only
    agent_imp = imp_df[imp_df['Feature'].str.contains('attacker_has_|defender_has_')].copy()
    
    if agent_imp.empty:
        print("No agent features found for MAWI extraction.")
        return
        
    # Clean names
    agent_imp['Agent'] = agent_imp['Feature'].apply(lambda x: x.replace('attacker_has_', '').replace('defender_has_', ''))
    agent_imp['Side'] = agent_imp['Feature'].apply(lambda x: 'Attack' if 'attacker' in x else 'Defend')
    
    # Normalize Importance to a Score (0-100 scale relative to max impact)
    # We want to keep direction (positive/negative)
    max_abs_imp = agent_imp['Importance'].abs().max()
    if max_abs_imp > 0:
        agent_imp['MAWI'] = (agent_imp['Importance'] / max_abs_imp) * 100
    else:
        agent_imp['MAWI'] = 0
        
    # Create dictionary structure
    # { "Jett": { "Attack": 85.5, "Defend": -12.0 }, ... }
    mawi_scores = {}
    
    for agent in agent_imp['Agent'].unique():
        mawi_scores[agent] = {}
        
        att_row = agent_imp[(agent_imp['Agent'] == agent) & (agent_imp['Side'] == 'Attack')]
        if not att_row.empty:
            mawi_scores[agent]['Attack'] = float(att_row.iloc[0]['MAWI'])
            
        def_row = agent_imp[(agent_imp['Agent'] == agent) & (agent_imp['Side'] == 'Defend')]
        if not def_row.empty:
            mawi_scores[agent]['Defend'] = float(def_row.iloc[0]['MAWI'])
            
    # Save
    print(f"Saving MAWI scores to {output_path}...")
    with open(output_path, 'w') as f:
        json.dump(mawi_scores, f, indent=4)
        
    return mawi_scores

if __name__ == "__main__":
    top_models, metrics, feats, df = train_candidate_models()
    
    if top_models:
        save_models(top_models, metrics, feats)
        
        # Use the best model (first in top_models) for MAWI
        best_model_name = list(top_models.keys())[0]
        best_model = top_models[best_model_name]
        
        print(f"Extracting MAWI from best model: {best_model_name}")
        extract_and_save_mawi(best_model, feats)

