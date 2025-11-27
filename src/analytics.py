import pandas as pd
import numpy as np

def calculate_agent_stats(df, side='All'):
    """
    Calculates Win Rate and Pick Rate for all agents, optionally filtered by side.
    
    Args:
        df (pd.DataFrame): The model_ready_rounds DataFrame.
        side (str): 'All', 'Attack', or 'Defend'.
        
    Returns:
        pd.DataFrame: DataFrame with columns ['Agent', 'Win Rate', 'Pick Rate', 'Rounds Played', 'Wins']
    """
    total_rounds = len(df)
    
    # Identify all agent columns
    agent_cols = [c for c in df.columns if c.startswith('attacker_has_')]
    agents = [c.replace('attacker_has_', '') for c in agent_cols]
    
    stats = []
    
    for agent in agents:
        # Attacker Side
        att_rounds = df[df[f'attacker_has_{agent}'] == 1]
        att_wins = att_rounds['attacker_win'].sum()
        att_played = len(att_rounds)
        
        # Defender Side
        def_rounds = df[df[f'defender_has_{agent}'] == 1]
        def_wins = (def_rounds['attacker_win'] == 0).sum()
        def_played = len(def_rounds)
        
        # Always calculate overall pick rate (Match Pick Rate)
        # Since agents are locked for the match, pick rate is constant.
        total_played_overall = att_played + def_played
        if total_rounds > 0:
            pick_rate = total_played_overall / (total_rounds * 2)
        else:
            pick_rate = 0.0

        if side == 'Attack':
            total_played_side = att_played
            total_wins_side = att_wins
        elif side == 'Defend':
            total_played_side = def_played
            total_wins_side = def_wins
        else:
            total_played_side = total_played_overall
            total_wins_side = att_wins + def_wins
        
        if total_played_side > 0:
            win_rate = total_wins_side / total_played_side
        else:
            win_rate = 0.0
            
        stats.append({
            'Agent': agent,
            'Win Rate': win_rate,
            'Pick Rate': pick_rate,
            'Rounds Played': total_played_side,
            'Wins': total_wins_side
        })
        
    return pd.DataFrame(stats).sort_values(by='Pick Rate', ascending=False)

def calculate_synergy_matrix(df, side='Attack'):
    """
    Calculates the win rate for every pair of agents when played together on the specified side.
    """
    # Get all agent columns
    agent_cols = [c for c in df.columns if c.startswith('attacker_has_')]
    agents = [c.replace('attacker_has_', '') for c in agent_cols]
    
    # Initialize matrix
    n_agents = len(agents)
    synergy_matrix = pd.DataFrame(index=agents, columns=agents, dtype=float)
    
    prefix = 'attacker' if side == 'Attack' else 'defender'
    
    for i in range(n_agents):
        for j in range(n_agents):
            if i == j:
                synergy_matrix.iloc[i, j] = 0.0 # Diagonal
                continue
                
            agent_a = agents[i]
            agent_b = agents[j]
            
            col_a = f'{prefix}_has_{agent_a}'
            col_b = f'{prefix}_has_{agent_b}'
            
            # Find rounds where BOTH are present
            pair_rounds = df[(df[col_a] == 1) & (df[col_b] == 1)]
            
            if len(pair_rounds) > 0:
                # Win condition depends on side
                if side == 'Attack':
                    win_rate = pair_rounds['attacker_win'].mean()
                else:
                    win_rate = (pair_rounds['attacker_win'] == 0).mean()
                    
                synergy_matrix.iloc[i, j] = win_rate
            else:
                synergy_matrix.iloc[i, j] = 0.0
                
    return synergy_matrix

def calculate_thriftiness(df):
    """
    Calculates Thriftiness Score: Average loadout cost per round win.
    Lower is better (more efficient).
    """
    # Filter for wins
    wins = df[df['attacker_win'] == 1].copy()
    
    agent_thriftiness = []
    
    # Get all agents
    agent_cols = [c for c in df.columns if c.startswith('attacker_has_')]
    agents = [c.replace('attacker_has_', '') for c in agent_cols]
    
    for agent in agents:
        # Find rounds where agent won
        # Agent could be on Attack (and Attack Won) OR Defend (and Defend Won)
        
        # 1. Agent on Attack & Attack Won
        att_wins = df[(df[f'attacker_has_{agent}'] == 1) & (df['attacker_win'] == 1)]
        cost_att = att_wins['winner_loadout_val'].mean()
        
        # 2. Agent on Defend & Defend Won
        def_wins = df[(df[f'defender_has_{agent}'] == 1) & (df['attacker_win'] == 0)]
        cost_def = def_wins['winner_loadout_val'].mean()
        
        # Weighted Average
        total_wins = len(att_wins) + len(def_wins)
        if total_wins > 0:
            # Handle NaN if one side has 0 wins
            cost_att = 0 if pd.isna(cost_att) else cost_att
            cost_def = 0 if pd.isna(cost_def) else cost_def
            
            avg_cost = ((cost_att * len(att_wins)) + (cost_def * len(def_wins))) / total_wins
        else:
            avg_cost = 0
            
        if total_wins > 10: # Minimum sample size
            agent_thriftiness.append({'Agent': agent, 'Thriftiness': avg_cost, 'Wins': total_wins})
            
    return pd.DataFrame(agent_thriftiness).sort_values('Thriftiness')

def calculate_eco_flip(df):
    """
    Calculates Eco-Flip Rate: Win rate when Team Loadout < 20k (Save/Eco) vs Full Buy.
    """
    # Define Eco Threshold
    ECO_LIMIT = 20000
    
    # We need to look at both sides.
    # Attacker Eco Wins / Attacker Eco Rounds
    
    def get_att_loadout(row):
        return row['winner_loadout_val'] if row['winner_side'] == 'Attack' else row['loser_loadout_val']
    
    def get_def_loadout(row):
        return row['winner_loadout_val'] if row['winner_side'] == 'Defend' else row['loser_loadout_val']
        
    df['att_loadout'] = df.apply(get_att_loadout, axis=1)
    df['def_loadout'] = df.apply(get_def_loadout, axis=1)
    
    # Attacker Eco Flips
    att_eco = df[df['att_loadout'] < ECO_LIMIT]
    att_eco_wins = att_eco['attacker_win'].sum()
    att_flip_rate = att_eco_wins / len(att_eco) if len(att_eco) > 0 else 0
    
    # Defender Eco Flips
    def_eco = df[df['def_loadout'] < ECO_LIMIT]
    def_eco_wins = (def_eco['attacker_win'] == 0).sum()
    def_flip_rate = def_eco_wins / len(def_eco) if len(def_eco) > 0 else 0
    
    return {
        'Attack Eco Win Rate': att_flip_rate,
        'Defend Eco Win Rate': def_flip_rate,
        'Overall Eco Win Rate': (att_eco_wins + def_eco_wins) / (len(att_eco) + len(def_eco)) if (len(att_eco) + len(def_eco)) > 0 else 0
    }

def calculate_snowball_potential(df):
    """
    Calculates Snowball Potential: Probability of winning the NEXT round after winning the CURRENT round.
    """
    # We need to sort by Match and Round Number
    df_sorted = df.sort_values(['Match Name', 'Map', 'Round Number'])
    
    # Shift winner to see next round winner
    df_sorted['next_winner_team'] = df_sorted.groupby(['Match Name', 'Map'])['winner_team'].shift(-1)
    
    # Check if winner is same
    df_sorted['snowball'] = df_sorted['winner_team'] == df_sorted['next_winner_team']
    
    snowball_rate = df_sorted['snowball'].mean()
    
    return snowball_rate

def calculate_side_bias(df):
    """
    Calculates Side Bias: Attack vs Defend Win Rates per Map.
    """
    bias = df.groupby('Map')['attacker_win'].mean().reset_index()
    bias.columns = ['Map', 'Attack Win Rate']
    bias['Defend Win Rate'] = 1 - bias['Attack Win Rate']
    return bias

def calculate_objective_focus(df):
    """
    Calculates Objective Focus: Win Method distribution.
    """
    # Methods: Detonated, Defused, Eliminated, Time Expired
    
    def classify_method(method):
        if method in ['Detonated', 'Defused']: return 'Objective'
        return 'Elimination'
        
    df['Win Type'] = df['Method'].apply(classify_method)
    return df['Win Type'].value_counts(normalize=True)

def calculate_role_distribution(df):
    """
    Calculates Win Rate by Role Composition (e.g. 2 Duelists).
    Requires mapping agents to roles.
    """
    # Simplified Role Mapping (Example)
    roles = {
        'Jett': 'Duelist', 'Raze': 'Duelist', 'Reyna': 'Duelist', 'Yoru': 'Duelist', 'Phoenix': 'Duelist', 'Neon': 'Duelist', 'Iso': 'Duelist',
        'Omen': 'Controller', 'Brimstone': 'Controller', 'Viper': 'Controller', 'Astra': 'Controller', 'Harbor': 'Controller', 'Clove': 'Controller',
        'Sova': 'Initiator', 'Breach': 'Initiator', 'Skye': 'Initiator', 'KAY/O': 'Initiator', 'Fade': 'Initiator', 'Gekko': 'Initiator',
        'Sage': 'Sentinel', 'Cypher': 'Sentinel', 'Killjoy': 'Sentinel', 'Chamber': 'Sentinel', 'Deadlock': 'Sentinel', 'Vyse': 'Sentinel'
    }
    
    # Get all agents present in columns
    agent_cols = [c for c in df.columns if c.startswith('attacker_has_')]
    agents = [c.replace('attacker_has_', '') for c in agent_cols]
    
    # For each role, sum the counts
    for role in ['Duelist', 'Controller', 'Initiator', 'Sentinel']:
        role_agents = [a for a in agents if roles.get(a) == role]
        # Sum attacker columns for this role
        att_cols = [f'attacker_has_{a}' for a in role_agents if f'attacker_has_{a}' in df.columns]
        if att_cols:
            df[f'att_{role}_count'] = df[att_cols].sum(axis=1)
        else:
            df[f'att_{role}_count'] = 0
        
    # Group by Duelist count
    if 'att_Duelist_count' in df.columns:
        duelist_stats = df.groupby('att_Duelist_count')['attacker_win'].mean().reset_index()
        duelist_stats.columns = ['Duelist Count', 'Win Rate']
        return duelist_stats
    else:
        return pd.DataFrame()

def calculate_ene(df):
    """
    Calculates Economy-Normalized Efficiency (ENE).
    Win Rate weighted by 'ene_weight'.
    """
    if 'ene_weight' not in df.columns:
        return pd.DataFrame()
        
    agent_ene = []
    
    # Get all agents
    agent_cols = [c for c in df.columns if c.startswith('attacker_has_')]
    agents = [c.replace('attacker_has_', '') for c in agent_cols]
    
    for agent in agents:
        # 1. Agent on Attack
        att_rounds = df[df[f'attacker_has_{agent}'] == 1]
        if len(att_rounds) > 0:
            # Weighted Win Rate
            # We want to sum weights of WON rounds / sum of weights of ALL rounds?
            # Or just average the weight for wins?
            # Definition: "Weight round wins based on loadout_value differences"
            # Let's say: ENE = (Sum of Weights for Wins) / (Total Rounds)
            
            att_wins = att_rounds[att_rounds['attacker_win'] == 1]
            att_score = att_wins['ene_weight'].sum()
            att_total = len(att_rounds)
        else:
            att_score = 0
            att_total = 0
            
        # 2. Agent on Defend
        def_rounds = df[df[f'defender_has_{agent}'] == 1]
        if len(def_rounds) > 0:
            def_wins = def_rounds[def_rounds['attacker_win'] == 0]
            def_score = def_wins['ene_weight'].sum() # Weight is calculated per round, same logic applies
            def_total = len(def_rounds)
        else:
            def_score = 0
            def_total = 0
            
        total_score = att_score + def_score
        total_rounds = att_total + def_total
        
        if total_rounds > 50: # Minimum sample
            ene = total_score / total_rounds
            # Compare to raw win rate
            raw_wr = (len(att_wins) + len(def_wins)) / total_rounds if total_rounds > 0 else 0
            
            agent_ene.append({
                'Agent': agent,
                'ENE': ene,
                'Raw Win Rate': raw_wr,
                'Rounds': total_rounds
            })
            
    return pd.DataFrame(agent_ene).sort_values('ENE', ascending=False)

def calculate_synergy_lift(df):
    """
    Calculates Synergy Lift: Observed Pair Win Rate - Expected Win Rate.
    Expected Win Rate = (Win Rate A + Win Rate B) / 2 (Simplified independent probability model)
    """
    # 1. Calculate Individual Win Rates first
    stats = calculate_agent_stats(df)
    wr_map = dict(zip(stats['Agent'], stats['Win Rate']))
    
    # 2. Calculate Pair Win Rates (Synergy Matrix)
    # We'll use the existing function but we need it in list format, not matrix
    # Let's re-implement a lightweight version for list output
    
    agent_cols = [c for c in df.columns if c.startswith('attacker_has_')]
    agents = [c.replace('attacker_has_', '') for c in agent_cols]
    n_agents = len(agents)
    
    lift_data = []
    
    # We only care about Attack side for now as it's the proactive side, or we can do overall.
    # Let's do Overall (Attack + Defend) for robustness
    
    for i in range(n_agents):
        for j in range(i + 1, n_agents): # Avoid duplicates and self
            agent_a = agents[i]
            agent_b = agents[j]
            
            # Find rounds with BOTH
            # Attack
            att_both = df[(df[f'attacker_has_{agent_a}'] == 1) & (df[f'attacker_has_{agent_b}'] == 1)]
            # Defend
            def_both = df[(df[f'defender_has_{agent_a}'] == 1) & (df[f'defender_has_{agent_b}'] == 1)]
            
            total_rounds = len(att_both) + len(def_both)
            
            if total_rounds > 30: # Min sample
                att_wins = att_both['attacker_win'].sum()
                def_wins = (def_both['attacker_win'] == 0).sum()
                
                obs_wr = (att_wins + def_wins) / total_rounds
                
                # Expected
                exp_wr = (wr_map.get(agent_a, 0.5) + wr_map.get(agent_b, 0.5)) / 2
                
                lift = obs_wr - exp_wr
                
                lift_data.append({
                    'Agent A': agent_a,
                    'Agent B': agent_b,
                    'Pair': f"{agent_a} + {agent_b}",
                    'Observed Win Rate': obs_wr,
                    'Expected Win Rate': exp_wr,
                    'Lift': lift,
                    'Rounds': total_rounds
                })
                
    return pd.DataFrame(lift_data).sort_values('Lift', ascending=False)

def calculate_first_engagement_conversion(df):
    """
    Calculates conversion rate of First Blood to Round Win.
    """
    if 'attacker_got_first_blood' not in df.columns:
        return pd.DataFrame()
        
    # We want to know: When Agent X gets FB, how often does their team win?
    
    fe_stats = []
    
    # Get all agents
    agent_cols = [c for c in df.columns if c.startswith('attacker_has_')]
    agents = [c.replace('attacker_has_', '') for c in agent_cols]
    
    for agent in agents:
        # Filter rounds where this agent got FB
        # We need to join with the first_blood_agent column
        if 'first_blood_agent' not in df.columns: break
        
        agent_fb_rounds = df[df['first_blood_agent'] == agent]
        
        if len(agent_fb_rounds) > 10:
            # Did their team win?
            # We need to know which team the agent was on for that round.
            # If agent was on Attack, did Attack win?
            # If agent was on Defend, did Defend win?
            
            # Helper to check win
            def check_win(row):
                # If agent is in attacker_agents, they are attacker.
                # We can check the one-hot cols
                is_att = row[f'attacker_has_{agent}'] == 1
                if is_att:
                    return row['attacker_win'] == 1
                else:
                    return row['attacker_win'] == 0
            
            wins = agent_fb_rounds.apply(check_win, axis=1).sum()
            wr = wins / len(agent_fb_rounds)
            
            fe_stats.append({
                'Agent': agent,
                'First Blood Win Rate': wr,
                'FB Rounds': len(agent_fb_rounds)
            })
            
    return pd.DataFrame(fe_stats).sort_values('First Blood Win Rate', ascending=False)

def calculate_patch_volatility(df):
    """
    Calculates the standard deviation of an agent's win rate across different patches/tournaments.
    Higher std dev = more volatile (meta dependent).
    """
    # Group by Agent and Tournament
    volatility = []
    
    agent_cols = [c for c in df.columns if c.startswith('attacker_has_')]
    agents = [c.replace('attacker_has_', '') for c in agent_cols]
    
    for agent in agents:
        # Get rounds where agent played (Attack or Defend)
        # Simplified: Just check if present in match
        # Actually we need to group by Tournament first
        
        tourney_wrs = []
        
        for tourney in df['Tournament'].unique():
            t_df = df[df['Tournament'] == tourney]
            
            # Agent rounds
            att_r = t_df[t_df[f'attacker_has_{agent}'] == 1]
            def_r = t_df[t_df[f'defender_has_{agent}'] == 1]
            
            total = len(att_r) + len(def_r)
            if total > 10:
                wins = att_r['attacker_win'].sum() + (def_r['attacker_win'] == 0).sum()
                tourney_wrs.append(wins / total)
                
        if len(tourney_wrs) >= 3:
            std_dev = np.std(tourney_wrs)
            volatility.append({
                'Agent': agent,
                'Volatility': std_dev,
                'Avg Win Rate': np.mean(tourney_wrs)
            })
            
    return pd.DataFrame(volatility).sort_values('Volatility', ascending=False)
