# Esports Balance & Performance Analytics (EBPA) Platform

## Overview
The EBPA Platform is an advanced data science project designed to empirically measure agent impact in Valorant using round-by-round data from VCT 2025.

## Features
- **Master Data Pipeline**: Aggregates 8 raw CSV files into a single `master_rounds_table.parquet` using DuckDB.
- **Feature Engineering**: Calculates economy advantage, infers round sides, and encodes agent compositions.
- **Win Probability Model**: Logistic Regression model to predict round wins based on economy and agents.
- **Patch Impact Analysis**: Statistical t-tests to measure performance changes pre/post patch.
- **Interactive Dashboard**: Streamlit app for exploring insights.

## Project Structure
```
EBPA_Platform/
├── data/
│   ├── raw/            # Original CSVs
│   └── processed/      # Parquet files
├── notebooks/          # Jupyter Notebooks for exploration
├── src/
│   ├── datamanager.py  # Data processing logic
│   ├── feature_engineer.py # Feature engineering
│   └── modeling.py     # ML models
├── tests/              # Pytest suite
├── dashboard.py        # Streamlit app
└── requirements.txt    # Dependencies
```

## Setup
1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Build Data**:
   ```bash
   python src/datamanager.py
   python src/feature_engineer.py
   ```

3. **Run Dashboard**:
   ```bash
   streamlit run dashboard.py
   ```

## Key Findings
- **Economy Matters**: `eco_diff` is the strongest predictor of round wins.
- **Agent Impact**: Specific agents (e.g., Jett, Viper) show statistically significant positive impact on Attack/Defense respectively.
- **Patch Analysis**: The tool allows dynamic analysis of any agent's patch history.

## Future Work
- Integrate map-specific models.
- Add more complex synergy features.
- Deploy to cloud (AWS/GCP).
