import streamlit as st

def inject_custom_css(theme):
    st.markdown(f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Kanit:wght@400;600;800&display=swap');
        
        /* GLOBAL THEME */
        .stApp {{ 
            background-color: {theme['bg_color']}; 
            color: {theme['text_color']}; 
            font-family: 'Kanit', sans-serif;
            background-image: {theme['gradient']};
        }}
        
        /* TYPOGRAPHY */
        h1, h2, h3, h4, h5, h6 {{ 
            font-family: 'Kanit', sans-serif; 
            text-transform: uppercase; 
            letter-spacing: 1.5px; 
            color: {theme['text_color']} !important; 
            font-weight: 800;
            text-shadow: 0 0 10px rgba(255, 70, 85, 0.3);
        }}
        
        /* CUSTOM SCROLLBAR */
        ::-webkit-scrollbar {{ width: 8px; }}
        ::-webkit-scrollbar-track {{ background: {theme['bg_color']}; }}
        ::-webkit-scrollbar-thumb {{ background: {theme['accent']}; border-radius: 0px; }}
        ::-webkit-scrollbar-thumb:hover {{ background: #D93644; }}
        
        /* HUD METRIC CARD */
        .hud-card {{
            background: {theme['card_bg']};
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
            border: 1px solid {theme['border_color']};
            border-left: 4px solid {theme['accent']};
            padding: 20px;
            margin-bottom: 20px;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            position: relative;
            overflow: hidden;
        }}
        .hud-card::after {{
            content: '';
            position: absolute;
            top: 0; right: 0;
            width: 15px; height: 15px;
            background: {theme['accent']};
            clip-path: polygon(100% 0, 0 0, 100% 100%);
            opacity: 0.8;
        }}
        .hud-card:hover {{
            transform: translateY(-5px) scale(1.02);
            box-shadow: 0 15px 30px rgba(0,0,0,0.2);
            border-color: {theme['accent']};
        }}
        .hud-label {{
            color: #9AA0A6;
            font-size: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 1.2px;
            margin-bottom: 8px;
            display: flex;
            align-items: center;
            gap: 8px;
        }}
        .hud-value {{
            color: {theme['text_color']};
            font-size: 2.2rem;
            font-weight: 800;
            line-height: 1;
            text-shadow: 0 0 20px rgba(255, 70, 85, 0.2);
        }}
        .hud-subtext {{
            color: {theme['secondary']};
            font-size: 0.9rem;
            margin-top: 8px;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 5px;
        }}
        .hud-subtext.negative {{ color: {theme['accent']}; }}
        .hud-details {{
            color: #9AA0A6;
            font-size: 0.75rem;
            margin-top: 6px;
            font-family: 'Kanit', sans-serif;
            opacity: 0.8;
            letter-spacing: 0.5px;
        }}
        
        /* BUTTONS */
        .stButton > button {{ 
            background: linear-gradient(135deg, {theme['accent']} 0%, #D93644 100%);
            color: white; 
            border: none; 
            border-radius: 0px; 
            text-transform: uppercase; 
            font-weight: 800; 
            letter-spacing: 1.5px;
            padding: 14px 28px;
            transition: all 0.2s ease;
            box-shadow: 0 4px 15px rgba(255, 70, 85, 0.4);
            clip-path: polygon(0 0, 100% 0, 100% 85%, 95% 100%, 0 100%);
        }}
        .stButton > button:hover {{ 
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(255, 70, 85, 0.6);
            filter: brightness(1.1);
        }}
        
        /* TABS */
        .stTabs [data-baseweb="tab-list"] {{ gap: 8px; background-color: transparent; }}
        .stTabs [data-baseweb="tab"] {{
            height: 55px;
            background-color: {theme['card_bg']};
            border: 1px solid {theme['border_color']};
            border-radius: 0px;
            color: #9AA0A6;
            font-family: 'Kanit', sans-serif;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 1px;
            transition: all 0.3s ease;
        }}
        .stTabs [aria-selected="true"] {{
            background-color: {theme['accent']} !important;
            color: white !important;
            border: 1px solid {theme['accent']};
            box-shadow: 0 0 15px rgba(255, 70, 85, 0.3);
        }}
        
        /* SIDEBAR */
        section[data-testid="stSidebar"] {{
            background-color: {theme['sidebar_bg']};
            border-right: 1px solid {theme['border_color']};
        }}
        section[data-testid="stSidebar"] .block-container {{
            padding-top: 2rem;
        }}
        
        /* SIDEBAR INPUTS */
        div[data-baseweb="select"] > div {{
            background-color: {theme['input_bg']};
            border: 1px solid {theme['border_color']};
            border-radius: 0px;
            color: {theme['text_color']};
            transition: all 0.2s ease;
        }}
        div[data-baseweb="select"]:hover > div {{
            border-color: {theme['accent']};
            box-shadow: 0 0 10px rgba(255, 70, 85, 0.2);
        }}
        div[data-baseweb="select"] span {{
            color: {theme['text_color']};
        }}
        
        /* TABLE STYLING */
        .holo-table {{
            width: 100%;
            border-collapse: separate;
            border-spacing: 0;
            color: {theme['text_color']};
            font-family: 'Kanit', sans-serif;
            margin-bottom: 20px;
            border: 1px solid {theme['border_color']};
        }}
        .holo-table th {{
            background-color: {theme['input_bg']};
            border-bottom: 2px solid {theme['accent']};
            text-align: left;
            padding: 15px;
            color: {theme['accent']};
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        .holo-table td {{
            background-color: {theme['card_bg']};
            border-bottom: 1px solid {theme['border_color']};
            padding: 12px 15px;
            font-weight: 400;
        }}
        .holo-table tr:hover td {{
            background-color: rgba(255, 70, 85, 0.1);
            color: {theme['text_color']};
        }}
        
        /* FOOTER */
        .sys-footer {{
            position: fixed;
            bottom: 0;
            left: 0;
            width: 100%;
            background-color: {theme['sidebar_bg']};
            border-top: 1px solid {theme['accent']};
            padding: 5px 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            z-index: 999;
            font-family: 'Kanit', sans-serif;
            font-size: 0.7rem;
            color: #9AA0A6;
            letter-spacing: 1px;
        }}
        .sys-footer span {{
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        .status-dot {{
            width: 8px;
            height: 8px;
            background-color: {theme['secondary']};
            border-radius: 50%;
            box-shadow: 0 0 5px {theme['secondary']};
        }}
        
        /* ACCESSIBILITY: REDUCED MOTION */
        @media (prefers-reduced-motion: reduce) {{
            .hud-card:hover, .stButton > button:hover {{ transform: none; }}
            * {{ transition: none !important; }}
        }}
        </style>
    """, unsafe_allow_html=True)

def render_metric_card(label, value, subtext=None, is_positive=True, icon="📊", details=None):
    color_class = "" if is_positive else "negative"
    arrow = "▲" if is_positive else "▼"
    subtext_html = f'<div class="hud-subtext {color_class}">{arrow} {subtext}</div>' if subtext else ""
    details_html = f'<div class="hud-details">{details}</div>' if details else ""
    
    st.markdown(f"""
<div class="hud-card" role="img" aria-label="{label}: {value}">
<div class="hud-label"><span>{icon}</span> {label}</div>
<div class="hud-value">{value}</div>
{subtext_html}
{details_html}
</div>
    """, unsafe_allow_html=True)

def render_alert(message, type="success", icon="✅"):
    colors = {
        "success": "rgba(0, 255, 188, 0.2)",
        "warning": "rgba(255, 165, 0, 0.2)",
        "error": "rgba(255, 70, 85, 0.2)",
        "info": "rgba(50, 150, 255, 0.2)"
    }
    border_colors = {
        "success": "#00FFBC",
        "warning": "#FFA500",
        "error": "#FF4655",
        "info": "#3296FF"
    }
    
    bg = colors.get(type, colors["info"])
    border = border_colors.get(type, border_colors["info"])
    
    st.markdown(f"""
    <div style="
        background-color: {bg}; 
        border: 1px solid {border}; 
        border-left: 5px solid {border};
        padding: 15px; 
        border-radius: 0px; 
        color: #ECE8E1; 
        font-family: 'Kanit', sans-serif;
        margin-top: 20px;
        display: flex;
        align-items: center;
        gap: 10px;
    ">
        <span style="font-size: 1.2rem;">{icon}</span>
        <span style="font-weight: 600; letter-spacing: 0.5px;">{message}</span>
    </div>
    """, unsafe_allow_html=True)

def render_footer(theme):
    st.markdown(f"""
    <div class="sys-footer">
        <span><div class="status-dot"></div> SYSTEM STATUS: OPTIMAL</span>
        <span>EBPA PROTOCOL v1.2.0</span>
        <span>PING: 14ms</span>
    </div>
    """, unsafe_allow_html=True)
