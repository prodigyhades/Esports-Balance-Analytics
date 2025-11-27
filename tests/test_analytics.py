import pytest
import pandas as pd
from src.analytics import calculate_agent_stats

def test_calculate_agent_stats():
    # Create dummy data
    data = {
        'attacker_win': [1, 0, 1, 0],
        'attacker_has_Jett': [1, 1, 0, 0],
        'defender_has_Jett': [0, 0, 1, 1],
        'attacker_has_Sova': [0, 1, 0, 1],
        'defender_has_Sova': [0, 0, 0, 0]
    }
    df = pd.DataFrame(data)
    
    stats = calculate_agent_stats(df)
    
    # Jett:
    # Round 1: Attacker (Win) -> Win
    # Round 2: Attacker (Loss) -> Loss
    # Round 3: Defender (Attacker Win) -> Loss
    # Round 4: Defender (Attacker Loss) -> Win
    # Total Played: 4. Wins: 2. Win Rate: 50%. Pick Rate: 4 / (4*2) = 50%.
    
    jett = stats[stats['Agent'] == 'Jett'].iloc[0]
    assert jett['Rounds Played'] == 4
    assert jett['Wins'] == 2
    assert jett['Win Rate'] == 0.5
    assert jett['Pick Rate'] == 0.5
    
    # Sova:
    # Round 2: Attacker (Loss) -> Loss
    # Round 4: Attacker (Loss) -> Loss
    # Total Played: 2. Wins: 0. Win Rate: 0%. Pick Rate: 2 / 8 = 25%.
    sova = stats[stats['Agent'] == 'Sova'].iloc[0]
    assert sova['Rounds Played'] == 2
    assert sova['Win Rate'] == 0.0
    assert sova['Pick Rate'] == 0.25
