import pandas as pd
import numpy as np

def clean_currency(x):
    if pd.isna(x) or x is None:
        return 0.0
    if isinstance(x, str):
        x = x.lower().replace(',', '').replace('$', '')
        if 'k' in x:
            return float(x.replace('k', '')) * 1000
        if 'm' in x:
            return float(x.replace('m', '')) * 1000000
        return float(x)
    return float(x)

def get_attacker_agents(row):
    if row['winner_side'] == 'Attack':
        return row['winner_agents']
    elif row['loser_side'] == 'Attack':
        return row['loser_agents']
    return []

def get_defender_agents(row):
    if row['winner_side'] == 'Defend':
        return row['winner_agents']
    elif row['loser_side'] == 'Defend':
        return row['loser_agents']
    return []

def engineer_features(input_path='data/processed/master_rounds_table.parquet', 
                      output_path='data/processed/model_ready_rounds.parquet'):
    print(f"Loading {input_path}...")
    df = pd.read_parquet(input_path)
    
    # Economy
    print("Engineering economy features...")
    df['winner_loadout_val'] = df['winner_loadout_val'].apply(clean_currency)
    df['loser_loadout_val'] = df['loser_loadout_val'].apply(clean_currency)
    df['eco_diff'] = df['winner_loadout_val'] - df['loser_loadout_val']
    
    # Economy-Normalized Efficiency (ENE) Weights
    # Weight = 1 + (Loadout Disadvantage / 30000)
    # If you win with less money, you get a higher weight.
    def calculate_ene_weight(row):
        # If winner had less money, positive weight
        if row['winner_loadout_val'] < row['loser_loadout_val']:
            disadvantage = row['loser_loadout_val'] - row['winner_loadout_val']
            return 1 + (disadvantage / 30000)
        return 1.0
        
    df['ene_weight'] = df.apply(calculate_ene_weight, axis=1)
    
    # First Engagement (First Blood)
    print("Engineering first blood features...")
    try:
        kills_path = input_path.replace('master_rounds_table.parquet', '').replace('processed/', 'raw/rounds_kills.csv')
        # Fallback if path construction fails or file not found
        if not os.path.exists(kills_path):
             kills_path = 'data/raw/rounds_kills.csv'
             
        if os.path.exists(kills_path):
            kills = pd.read_csv(kills_path)
            # Filter for First Bloods (1st kill of the round)
            # Assuming data is sorted by time, but let's be safe: Group by Match, Map, Round and take min Kill Time
            # Actually, usually 'Kill Time' is in seconds/millis. 
            # Let's assume the first row per round in the CSV is the first kill if sorted, 
            # OR we find the min kill time.
            
            # For simplicity and speed, let's assume we can group by Match/Map/Round and pick the one with lowest Kill Time
            # Note: This might be expensive on large data.
            
            # Optimization: Just get columns we need
            cols_needed = ['Match Name', 'Map', 'Round Number', 'Killer Name', 'Killer Team', 'Kill Time']
            # Check if columns exist (handling potential schema variations)
            available_cols = kills.columns.tolist()
            use_cols = [c for c in cols_needed if c in available_cols]
            
            if len(use_cols) >= 5:
                fb_df = kills[use_cols].sort_values('Kill Time').groupby(['Match Name', 'Map', 'Round Number']).first().reset_index()
                
                # Rename for merge
                fb_df = fb_df.rename(columns={
                    'Killer Name': 'first_blood_agent',
                    'Killer Team': 'first_blood_team'
                })
                
                # Merge into master df
                df = df.merge(fb_df[['Match Name', 'Map', 'Round Number', 'first_blood_agent', 'first_blood_team']], 
                              on=['Match Name', 'Map', 'Round Number'], 
                              how='left')
                
                # Feature: Did Attacker get First Blood?
                def check_att_fb(row):
                    if pd.isna(row['first_blood_team']): return None
                    # We need to know which team is Attacking.
                    # winner_side tells us who WON the round and what side they were on.
                    # If winner_side is Attack, then winner_team is Attack Team.
                    # If winner_side is Defend, then loser_team is Attack Team.
                    
                    att_team = row['winner_team'] if row['winner_side'] == 'Attack' else row['loser_team']
                    return 1 if row['first_blood_team'] == att_team else 0
                    
                df['attacker_got_first_blood'] = df.apply(check_att_fb, axis=1)
                
            else:
                print("Warning: rounds_kills.csv missing required columns for First Blood.")
        else:
            print(f"Warning: {kills_path} not found. Skipping First Blood features.")
            
    except Exception as e:
        print(f"Error processing kills data: {e}")

    # Sides & Agents
    print("Engineering agent features...")
    df['attacker_agents'] = df.apply(get_attacker_agents, axis=1)
    df['defender_agents'] = df.apply(get_defender_agents, axis=1)
    
    # Get all unique agents
    all_agents = set()
    for agents in df['winner_agents']:
        if agents is not None:
            all_agents.update(agents)
    all_agents = sorted(list(all_agents))
    
    # One-Hot Encode
    for agent in all_agents:
        # Attacker
        df[f'attacker_has_{agent}'] = df['attacker_agents'].apply(lambda x: 1 if x is not None and agent in x else 0)
        # Defender
        df[f'defender_has_{agent}'] = df['defender_agents'].apply(lambda x: 1 if x is not None and agent in x else 0)
        
    # Synergies
    if 'Waylay' in all_agents and 'Yoru' in all_agents:
        df['attacker_has_waylay_yoru'] = df['attacker_has_Waylay'] & df['attacker_has_Yoru']
        df['defender_has_waylay_yoru'] = df['defender_has_Waylay'] & df['defender_has_Yoru']
        
    # Save
    print(f"Saving to {output_path}...")
    df.to_parquet(output_path)
    print(f"Done! Shape: {df.shape}")

if __name__ == "__main__":
    engineer_features()
