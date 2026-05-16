import streamlit as st

LIGHT = {
    "bg":          "#f4f6f4",
    "card":        "#ffffff",
    "border":      "#d4ead4",
    "text":        "#1a2e1a",
    "subtext":     "#6b7c6b",
    "accent":      "#1D9E75",
    "accent2":     "#0F6E56",
    "input_bg":    "#f9fdf9",
    "nav_bg":      "#ffffff",
    "stat_bg":     "#eef5ee",
    "tag_bg":      "#E1F5EE",
    "tag_text":    "#0F6E56",
    "danger":      "#c0392b",
    "warning_bg":  "#FAEEDA",
    "warning_txt": "#BA7517",
}

DARK = {
    "bg":          "#0f1a0f",
    "card":        "#1a2e1a",
    "border":      "#2a4a2a",
    "text":        "#e8f5e8",
    "subtext":     "#8aaa8a",
    "accent":      "#5DCAA5",
    "accent2":     "#9FE1CB",
    "input_bg":    "#162816",
    "nav_bg":      "#1a2e1a",
    "stat_bg":     "#162816",
    "tag_bg":      "#0F3020",
    "tag_text":    "#5DCAA5",
    "danger":      "#e74c3c",
    "warning_bg":  "#2a1f0a",
    "warning_txt": "#EF9F27",
}

def get_theme():
    return DARK if st.session_state.get("dark_mode", False) else LIGHT

def inject_global_css():
    t = get_theme()
    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@400;600;700&family=DM+Sans:wght@400;500&display=swap');

*, *::before, *::after {{ box-sizing: border-box; }}

.stApp {{
    background-color: {t['bg']} !important;
    font-family: 'DM Sans', sans-serif !important;
}}

[data-testid="stSidebar"] {{ display: none !important; }}
#MainMenu, footer, header {{ visibility: hidden; }}

h1,h2,h3,h4 {{
    font-family: 'Sora', sans-serif !important;
    color: {t['text']} !important;
}}

p, li, span, div {{
    color: {t['text']};
}}

/* ---- INPUTS ---- */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div > div {{
    border-radius: 10px !important;
    border: 1px solid {t['border']} !important;
    background: {t['input_bg']} !important;
    color: {t['text']} !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 14px !important;
}}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {{
    border-color: {t['accent']} !important;
    box-shadow: 0 0 0 3px {t['accent']}22 !important;
}}
.stTextInput > div > div > input::placeholder,
.stTextArea > div > div > textarea::placeholder {{
    color: {t['subtext']} !important;
}}

/* ---- BUTTONS ---- */
.stButton > button {{
    background: {t['accent']} !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'Sora', sans-serif !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    padding: 9px 20px !important;
    transition: background 0.2s !important;
}}
.stButton > button:hover {{
    background: {t['accent2']} !important;
}}

/* ---- RADIO ---- */
.stRadio > div[role="radiogroup"] {{
    display: flex;
    background: {t['stat_bg']};
    border-radius: 12px;
    padding: 4px;
    gap: 2px;
}}
.stRadio > div[role="radiogroup"] > label {{
    flex: 1;
    text-align: center;
    padding: 7px 10px !important;
    border-radius: 9px !important;
    border: none !important;
    background: transparent !important;
    cursor: pointer;
    transition: all 0.18s;
}}
.stRadio > div[role="radiogroup"] > label > div {{
    color: {t['subtext']} !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    font-family: 'DM Sans', sans-serif !important;
}}
.stRadio div[role="radiogroup"] label[data-checked="true"] {{
    background: {t['card']} !important;
    box-shadow: 0 1px 4px rgba(0,0,0,0.12) !important;
}}
.stRadio div[role="radiogroup"] label[data-checked="true"] > div {{
    color: {t['accent']} !important;
    font-weight: 600 !important;
}}

/* ---- FILE UPLOADER ---- */
.stFileUploader > div {{
    border: 2px dashed {t['border']} !important;
    border-radius: 12px !important;
    background: {t['input_bg']} !important;
}}

/* ---- ALERTS ---- */
.stSuccess {{ background: {t['tag_bg']} !important; border-color: {t['accent']} !important; }}
.stError   {{ background: #3a0a0a !important; }}

/* ---- SHARED COMPONENTS ---- */
.ec-navbar {{
    background: {t['nav_bg']};
    border: 1px solid {t['border']};
    border-radius: 16px;
    padding: 13px 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 22px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}}

.ec-brand {{
    font-family: 'Sora', sans-serif;
    font-size: 17px;
    font-weight: 700;
    color: {t['text']};
    letter-spacing: -0.3px;
    text-decoration: none;
}}
.ec-brand span {{ color: {t['accent']}; }}

.ec-card {{
    background: {t['card']};
    border: 1px solid {t['border']};
    border-radius: 16px;
    padding: 20px;
    margin-bottom: 14px;
}}

.ec-tag {{
    display: inline-block;
    background: {t['tag_bg']};
    color: {t['tag_text']};
    border-radius: 6px;
    font-size: 11px;
    font-weight: 600;
    padding: 3px 9px;
    letter-spacing: 0.3px;
}}

.field-label {{
    font-size: 11px;
    font-weight: 600;
    color: {t['subtext']};
    letter-spacing: 0.6px;
    text-transform: uppercase;
    margin-bottom: 5px;
}}

.page-title {{
    font-family: 'Sora', sans-serif;
    font-size: 22px;
    font-weight: 700;
    color: {t['text']};
    letter-spacing: -0.4px;
    margin-bottom: 4px;
}}

.page-sub {{
    font-size: 13px;
    color: {t['subtext']};
    margin-bottom: 20px;
}}

.stat-card {{
    background: {t['stat_bg']};
    border-radius: 13px;
    padding: 15px 16px;
    text-align: center;
    border: 1px solid {t['border']};
}}

.stat-num {{
    font-family: 'Sora', sans-serif;
    font-size: 24px;
    font-weight: 700;
    color: {t['accent']};
}}

.stat-lbl {{
    font-size: 11px;
    color: {t['subtext']};
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.4px;
    margin-top: 2px;
}}

.xp-bar-wrap {{
    background: {t['border']};
    border-radius: 999px;
    height: 8px;
    overflow: hidden;
    margin-top: 6px;
}}
.xp-bar-fill {{
    height: 100%;
    background: {t['accent']};
    border-radius: 999px;
    transition: width 0.4s ease;
}}

.badge {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: {t['card']};
    border: 1px solid {t['border']};
    border-radius: 10px;
    padding: 8px 14px;
    font-size: 13px;
    font-weight: 500;
    color: {t['text']};
    margin: 4px;
}}

.danger-btn .stButton > button {{
    background: {t['danger']} !important;
}}

.outline-btn .stButton > button {{
    background: transparent !important;
    border: 1px solid {t['border']} !important;
    color: {t['subtext']} !important;
}}
.outline-btn .stButton > button:hover {{
    background: {t['stat_bg']} !important;
}}

</style>
""", unsafe_allow_html=True)

def navbar(active_page="Dashboard"):
    t = get_theme()
    username = st.session_state.get("username", "User")
    initials = "".join([p[0].upper() for p in username.split("_")[:2]]) if "_" in username else username[:2].upper()
    xp = st.session_state.get("xp", 0)
    level = max(1, xp // 100 + 1)
    mode_icon = "☀️" if st.session_state.get("dark_mode", False) else "🌙"

    c1, c2, c3 = st.columns([3, 5, 2])
    with c1:
        st.markdown(f"""
        <div style='display:flex;align-items:center;gap:10px;padding:8px 0;'>
            <div style='width:36px;height:36px;background:linear-gradient(135deg,#5DCAA5,#1D9E75);
                border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:18px;'>🎓</div>
            <span style='font-family:Sora,sans-serif;font-size:17px;font-weight:700;
                color:{t["text"]};letter-spacing:-0.3px;'>Edu<span style="color:{t['accent']}">Caps</span> Lite</span>
        </div>""", unsafe_allow_html=True)

    with c2:
        pages = ["Dashboard","Notes","AI Assistant","Smart Search","Sharing","Timetable","Leaderboard"]
        cols = st.columns(len(pages))
        page_map = {
            "Dashboard":    "app",
            "Notes":        "pages/Notes",
            "AI Assistant": "pages/AI_Assistant",
            "Smart Search": "pages/Smart_Search",
            "Sharing":      "pages/Notes_Sharing",
            "Timetable":    "pages/Timetable",
            "Leaderboard":  "pages/Leaderboard",
        }
        for col, pg in zip(cols, pages):
            with col:
                is_active = pg == active_page
                style = f"color:{t['accent']};font-weight:700;" if is_active else f"color:{t['subtext']};font-weight:500;"
                st.markdown(f"<div style='font-size:12px;{style}text-align:center;padding:6px 0;cursor:pointer;'>{pg}</div>", unsafe_allow_html=True)

    with c3:
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button(mode_icon, key="theme_toggle_nav", help="Toggle dark/light mode"):
                st.session_state.dark_mode = not st.session_state.get("dark_mode", False)
                st.rerun()
        with col_b:
            st.markdown(f"""<div style='display:flex;align-items:center;gap:8px;'>
                <div style='width:32px;height:32px;border-radius:50%;background:{t["tag_bg"]};
                    display:flex;align-items:center;justify-content:center;font-size:11px;
                    font-weight:700;color:{t["tag_text"]};'>{initials}</div>
                <div style='font-size:11px;color:{t["subtext"]};'>Lv.{level}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown(f"<hr style='border:none;border-top:1px solid {t['border']};margin:4px 0 18px;'>", unsafe_allow_html=True)

def require_login():
    if not st.session_state.get("logged_in", False):
        st.warning("Please login first.")
        st.stop()
