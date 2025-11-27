import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import os

from src.modeling import load_models, analyze_patch_impact
from src.analytics import (
    calculate_agent_stats, calculate_synergy_matrix, calculate_ene, 
    calculate_synergy_lift, calculate_first_engagement_conversion, calculate_patch_volatility
)
from src.config import THEMES, TOURNEY_DATES, MODEL_READY_DATA_PATH, MAWI_SCORES_PATH
from src.ui import inject_custom_css, render_metric_card, render_footer, render_alert

# --- CONFIGURATION ---
st.set_page_config(
    page_title="EBPA | Valorant Analytics",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- DATA LOADING ---
@st.cache_resource
def load_app_data():
    # Load Models
    top_models, metrics, feats = load_models()
    
    # Load Data
    try:
        df = pd.read_parquet(MODEL_READY_DATA_PATH)
        # Add target column if missing (required for analytics)
        if 'attacker_win' not in df.columns and 'winner_side' in df.columns:
            df['attacker_win'] = (df['winner_side'] == 'Attack').astype(int)
    except FileNotFoundError:
        st.error("Data file not found. Please run the data pipeline.")
        return None, None, None, None
        
    return top_models, metrics, feats, df

@st.cache_data
def load_mawi_scores():
    try:
        with open(MAWI_SCORES_PATH, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

with st.spinner("INITIALIZING OPS PANEL... DECRYPTING DATA STREAMS..."):
    top_models, metrics, feats, raw_df = load_app_data()
    mawi_scores = load_mawi_scores()

if raw_df is None:
    st.stop()

# --- SIDEBAR ---
st.sidebar.title("OPS PANEL")
st.sidebar.markdown("---")

# 1. Global Filters
with st.sidebar.expander("🌍 GLOBAL SETTINGS", expanded=True):
    # Theme Selector
    selected_theme_name = st.selectbox("THEME", list(THEMES.keys()), index=0)
    theme = THEMES[selected_theme_name]
    inject_custom_css(theme)

    # Patch Filter
    raw_df['match_date'] = raw_df['Tournament'].map(TOURNEY_DATES)
    raw_df['match_date'] = pd.to_datetime(raw_df['match_date'])
    
    patch_filter = st.selectbox("ACT / PATCH", ["All Time", "Pre-Mid-Season", "Post-Mid-Season"])
    
    filtered_df = raw_df.copy()
    if patch_filter == "Pre-Mid-Season":
        filtered_df = filtered_df[filtered_df['match_date'] < '2025-05-01']
    elif patch_filter == "Post-Mid-Season":
        filtered_df = filtered_df[filtered_df['match_date'] >= '2025-05-01']

    # Map Filter
    available_maps = sorted(raw_df['Map'].unique())
    selected_map = st.selectbox("MAP", ["All Maps"] + available_maps)
    
    if selected_map != "All Maps":
        filtered_df = filtered_df[filtered_df['Map'] == selected_map]

with st.sidebar.expander("🔍 DRILL-DOWN", expanded=True):
    # Side Filter
    side_filter = st.selectbox("SIDE SELECTION", ["Overall", "Attack Side", "Defend Side"])
    side_map = {"Overall": "All", "Attack Side": "Attack", "Defend Side": "Defend"}
    selected_side = side_map[side_filter]

st.sidebar.markdown("---")

# 2. Model Selection
st.sidebar.header("PREDICTION ENGINE")
if top_models:
    model_names = list(top_models.keys())
    selected_model_name = st.sidebar.selectbox("ACTIVE MODEL", model_names, index=0)
    selected_model = top_models[selected_model_name]
    
    # Get accuracy safely
    if metrics is not None and not metrics.empty:
        model_acc = metrics[metrics['Model'] == selected_model_name]['Accuracy'].values[0]
        st.sidebar.metric("MODEL ACCURACY", f"{model_acc:.1%}")
    else:
        st.sidebar.warning("Model metrics unavailable.")
else:
    st.sidebar.error("No models loaded. Please train models first.")
    selected_model = None

st.sidebar.markdown("---")

# --- RE-CALCULATE STATS BASED ON FILTERS ---
stats = calculate_agent_stats(filtered_df, side=selected_side)

# --- HEADER ---
st.title("EBPA // BALANCE PROTOCOL")
st.markdown(f"**ACTIVE MODEL: {selected_model_name.upper() if selected_model else 'N/A'}** | **CONTEXT: {patch_filter.upper()}** | **SIDE: {side_filter.upper()}** | **MAP: {selected_map.upper()}**")
st.markdown("---")

# --- TABS ---
tab1, tab2, tab3, tab4 = st.tabs(["🦅 EXECUTIVE SUMMARY", "🧪 DEEP DIVE STATS", "🧠 MODEL DIAGNOSTICS", "⚖️ PATCH IMPACT"])

# --- TAB 1: EXECUTIVE SUMMARY ---
with tab1:
    # Metric Cards
    col1, col2, col3 = st.columns(3)
    
    if not stats.empty:
        top_agent = stats.sort_values('Win Rate', ascending=False).iloc[0]
        with col1: 
            render_metric_card(
                "HIGHEST WIN RATE", 
                f"{top_agent['Win Rate']:.1%}", 
                f"{top_agent['Agent']}", 
                is_positive=True, 
                icon="🏆",
                details=f"{top_agent['Wins']:,} Wins / {top_agent['Rounds Played']:,} Rounds"
            )
        
        most_picked = stats.sort_values('Pick Rate', ascending=False).iloc[0]
        total_rounds = len(filtered_df)
        with col2: 
            render_metric_card(
                "HIGHEST PICK RATE", 
                f"{most_picked['Pick Rate']:.1%}", 
                f"{most_picked['Agent']}", 
                is_positive=True, 
                icon="👁️",
                details=f"{most_picked['Rounds Played']:,} Picks / {total_rounds * 2:,} Slots"
            )
        
        low_agent = stats.sort_values('Win Rate', ascending=True).iloc[0]
        with col3: 
            render_metric_card(
                "LOWEST WIN RATE", 
                f"{low_agent['Win Rate']:.1%}", 
                f"{low_agent['Agent']}", 
                is_positive=False, 
                icon="🩹",
                details=f"{low_agent['Wins']:,} Wins / {low_agent['Rounds Played']:,} Rounds"
            )
        
        st.markdown("---")
        
        # Scatter Plot
        st.markdown("### META DOMINANCE MATRIX")
        avg_wr = stats['Win Rate'].mean()
        avg_pr = stats['Pick Rate'].mean()
        
        def generate_narrative(row):
            if row['Win Rate'] > avg_wr and row['Pick Rate'] > avg_pr: return "META DEFINING"
            elif row['Win Rate'] > avg_wr and row['Pick Rate'] < avg_pr: return "SLEEPER PICKS"
            elif row['Win Rate'] < avg_wr and row['Pick Rate'] > avg_pr: return "OFF-META"
            else: return "SUB-OPTIMAL"
        
        stats['Category'] = stats.apply(generate_narrative, axis=1)
        
        fig = px.scatter(
            stats, x="Pick Rate", y="Win Rate", text="Agent", color="Category",
            color_discrete_map={"META DEFINING": "#FF4655", "SLEEPER PICKS": "#00FFBC", "OFF-META": "#FFA500", "SUB-OPTIMAL": "#5E6873"},
            hover_data=["Rounds Played", "Wins"], height=600
        )
        fig.add_hline(y=avg_wr, line_dash="dash", line_color="white", annotation_text="Avg Win Rate")
        fig.add_vline(x=avg_pr, line_dash="dash", line_color="white", annotation_text="Avg Pick Rate")
        fig.update_traces(textposition='top center', marker=dict(size=14, line=dict(width=2, color='#0F1923')))
        
        # Advanced Chart Theming
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#ECE8E1',
            font_family='Kanit',
            xaxis=dict(showgrid=True, gridcolor='#333', zeroline=False),
            yaxis=dict(showgrid=True, gridcolor='#333', zeroline=False),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No data available for the selected filters.")

# --- TAB 2: DEEP DIVE STATS ---
with tab2:
    st.markdown("### ADVANCED METRICS LAB")
    
    # 1. MAWI Scores
    st.markdown("#### MODEL-ADJUSTED WIN IMPACT (MAWI)")
    st.markdown("Normalized impact score (0-100) derived from machine learning feature importance, isolating agent impact from other variables.")
    
    if mawi_scores:
        # Prepare Data
        mawi_data = []
        for agent, scores in mawi_scores.items():
            if selected_side == "All":
                # Average if overall
                score = (scores.get('Attack', 0) + scores.get('Defend', 0)) / 2
            elif selected_side == "Attack":
                score = scores.get('Attack', 0)
            else:
                score = scores.get('Defend', 0)
            mawi_data.append({'Agent': agent, 'MAWI': score})
            
        mawi_df = pd.DataFrame(mawi_data).sort_values('MAWI', ascending=True) # Sort for bar chart
        
        # Color based on positive/negative
        mawi_df['Color'] = mawi_df['MAWI'].apply(lambda x: '#00FFBC' if x >= 0 else '#FF4655')
        
        fig_mawi = px.bar(
            mawi_df, y='Agent', x='MAWI', orientation='h',
            title=f"MAWI Scores ({selected_side})",
            text_auto='.1f'
        )
        fig_mawi.update_traces(marker_color=mawi_df['Color'])
        fig_mawi.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#ECE8E1',
            font_family='Kanit',
            xaxis=dict(showgrid=True, gridcolor='#333'),
            height=600
        )
        st.plotly_chart(fig_mawi, use_container_width=True)
    else:
        st.warning("MAWI Scores not available. Run modeling pipeline.")
        
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### SYNERGY LIFT")
        st.markdown("Win Rate increase when agents play together vs expected.")
        lift_df = calculate_synergy_lift(filtered_df)
        
        if not lift_df.empty:
            # Heatmap of Lift
            # Pivot to matrix
            lift_matrix = lift_df.pivot(index='Agent A', columns='Agent B', values='Lift')
            
            fig_lift = px.imshow(
                lift_matrix,
                labels=dict(x="Agent B", y="Agent A", color="Lift"),
                color_continuous_scale='RdBu_r',
                color_continuous_midpoint=0
            )
            fig_lift.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='#ECE8E1',
                font_family='Kanit'
            )
            st.plotly_chart(fig_lift, use_container_width=True)
        else:
            st.info("Insufficient data for Synergy Lift.")
            
    with col2:
        st.markdown("#### ECONOMY-NORMALIZED EFFICIENCY (ENE)")
        st.markdown("Win Rate weighted by loadout disadvantage.")
        ene_df = calculate_ene(filtered_df)
        
        if not ene_df.empty:
            fig_ene = px.scatter(
                ene_df, x='Raw Win Rate', y='ENE', text='Agent',
                size='Rounds', color='ENE',
                color_continuous_scale='Viridis',
                title="ENE vs Raw Win Rate"
            )
            # Add diagonal line (where ENE = Raw WR)
            fig_ene.add_shape(type="line", x0=0, y0=0, x1=1, y1=1, line=dict(color="white", dash="dash"))
            
            fig_ene.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='#ECE8E1',
                font_family='Kanit'
            )
            st.plotly_chart(fig_ene, use_container_width=True)
        else:
            st.info("ENE data unavailable (requires feature engineering).")

    st.markdown("---")
    st.markdown("#### FIRST ENGAGEMENT CONVERSION")
    fe_df = calculate_first_engagement_conversion(filtered_df)
    if not fe_df.empty:
        fig_fe = px.bar(
            fe_df.head(10), x='Agent', y='First Blood Win Rate',
            color='First Blood Win Rate', color_continuous_scale='Magma',
            title="Round Win Rate after getting First Blood"
        )
        fig_fe.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#ECE8E1',
            font_family='Kanit'
        )
        st.plotly_chart(fig_fe, use_container_width=True)

# --- TAB 3: MODEL DIAGNOSTICS ---
with tab3:
    st.markdown("### MODEL PERFORMANCE COMPARISON")
    
    if metrics is not None and not metrics.empty:
        # Convert dataframe to HTML with custom classes
        html_table = metrics.to_html(classes="holo-table", index=False, float_format="{:.2%}".format)
        st.markdown(html_table, unsafe_allow_html=True)
        
        best_model_row = metrics.iloc[0]
        st.success(f"**RECOMMENDATION**: {best_model_row['Model']} is the best performing model.")
    else:
        st.info("No model metrics available.")

# --- TAB 4: PATCH IMPACT ---
with tab4:
    st.markdown("### TEMPORAL IMPACT ANALYSIS")
    st.markdown("Analyze how an agent's win rate changed after a specific patch/date.")
    
    col_a, col_b = st.columns(2)
    with col_a:
        # Get all agents from columns
        agent_cols = [c.replace('attacker_has_', '') for c in raw_df.columns if c.startswith('attacker_has_')]
        target_agent = st.selectbox("Select Agent", sorted(agent_cols))
    
    with col_b:
        patch_date_input = st.date_input("Patch Date", value=pd.to_datetime("2025-05-01"))
    
    if st.button("ANALYZE IMPACT"):
        impact_res = analyze_patch_impact(raw_df, target_agent, str(patch_date_input))
        
        if impact_res:
            c1, c2, c3 = st.columns(3)
            
            with c1:
                render_metric_card(
                    "WIN RATE BEFORE", 
                    f"{impact_res['wr_before']:.1%}", 
                    icon="⏮️",
                    details=f"N={impact_res['n_before']} Rounds"
                )
            
            delta = impact_res['wr_after'] - impact_res['wr_before']
            with c2:
                render_metric_card(
                    "WIN RATE AFTER", 
                    f"{impact_res['wr_after']:.1%}", 
                    subtext=f"{delta:+.1%}",
                    is_positive=delta >= 0,
                    icon="⏭️",
                    details=f"N={impact_res['n_after']} Rounds"
                )
            
            is_sig = impact_res['p_value'] < 0.05
            sig_text = "SIGNIFICANT" if is_sig else "NOT SIGNIFICANT"
            with c3:
                render_metric_card(
                    "STAT. SIGNIFICANCE", 
                    f"p={impact_res['p_value']:.4f}", 
                    subtext=sig_text,
                    is_positive=is_sig, # Green if significant
                    icon="🧪"
                )
            
            if is_sig:
                render_alert(f"CONFIRMED: The change in {target_agent}'s performance is statistically significant.", type="success")
            else:
                render_alert(f"INCONCLUSIVE: The change in {target_agent}'s performance is NOT statistically significant (could be noise).", type="warning", icon="⚠️")
        else:
            render_alert("Could not analyze impact (insufficient data).", type="error", icon="🚫")

render_footer(theme)

