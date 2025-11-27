import os

# --- PATHS ---
DATA_DIR = os.path.join('data')
RAW_DATA_DIR = os.path.join(DATA_DIR, 'raw')
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, 'processed')
MODELS_DIR = os.path.join(DATA_DIR, 'models')

# Ensure directories exist
os.makedirs(MODELS_DIR, exist_ok=True)

MASTER_DATA_PATH = os.path.join(PROCESSED_DATA_DIR, 'master_rounds_table.parquet')
MODEL_READY_DATA_PATH = os.path.join(PROCESSED_DATA_DIR, 'model_ready_rounds.parquet')
MAWI_SCORES_PATH = os.path.join(PROCESSED_DATA_DIR, 'agent_impact_scores.json')
SAVED_MODELS_PATH = os.path.join(MODELS_DIR, 'trained_models.pkl')

# --- TOURNAMENT DATES ---
TOURNEY_DATES = {
    'VCT 2025: Americas Kickoff': '2025-02-15',
    'VCT 2025: China Kickoff': '2025-02-20',
    'VCT 2025: EMEA Kickoff': '2025-02-20',
    'VCT 2025: Pacific Kickoff': '2025-02-17',
    'VCT 2025: Masters Madrid': '2025-03-14',
    'VCT 2025: Masters Shanghai': '2025-05-23',
    'Valorant Champions 2025': '2025-08-06'
}

# --- THEMES ---
THEMES = {
    "DARK MODE": {
        "bg_color": "#0F1923",
        "text_color": "#ECE8E1",
        "card_bg": "rgba(31, 35, 38, 0.8)",
        "accent": "#FF4655",
        "secondary": "#00FFBC",
        "gradient": "radial-gradient(circle at 50% 50%, #1F2326 0%, #0F1923 100%)",
        "sidebar_bg": "#0F1923",
        "input_bg": "#1F2326",
        "border_color": "rgba(255, 255, 255, 0.1)"
    },
    "LIGHT MODE": {
        "bg_color": "#ECE8E1",
        "text_color": "#0F1923",
        "card_bg": "rgba(255, 255, 255, 0.9)",
        "accent": "#FF4655",
        "secondary": "#00FFBC", # Keep accents same for brand identity
        "gradient": "linear-gradient(135deg, #ECE8E1 0%, #D6D1C9 100%)",
        "sidebar_bg": "#D6D1C9",
        "input_bg": "#FFFFFF",
        "border_color": "rgba(15, 25, 35, 0.1)"
    }
}
