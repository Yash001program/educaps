
import streamlit as st
import os, json
from db import init_db, create_user, check_login, update_password, get_stats, update_streak, add_xp
from theme import inject_global_css, get_theme, navbar

# ── Page config ───────────────────────────────────────────────────
st.set_page_config(page_title="EduCaps Lite", page_icon="🎓", layout="wide",
                   initial_sidebar_state="collapsed")

init_db()

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

inject_global_css()
t = get_theme()

# ═══════════════════════════════════════════════════════════════════
#  LOGIN / SIGNUP SCREEN
# ═══════════════════════════════════════════════════════════════════
if not st.session_state.logged_in:

    # Dark mode toggle top-right
    _, tm_col = st.columns([8, 1])
    with tm_col:
        mode_icon = "☀️" if st.session_state.dark_mode else "🌙"
        if st.button(mode_icon, key="login_theme"):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()

    _, center, _ = st.columns([1, 1.3, 1])
    with center:
        st.markdown(f"""
        <div style='text-align:center;margin-bottom:28px;'>
            <div style='width:64px;height:64px;background:linear-gradient(135deg,#5DCAA5,#1D9E75);
                border-radius:18px;display:flex;align-items:center;justify-content:center;
                font-size:32px;margin:0 auto 14px;box-shadow:0 6px 20px rgba(29,158,117,0.25);'>🎓</div>
            <p style='font-family:Sora,sans-serif;font-size:28px;font-weight:700;
                color:{t["text"]};letter-spacing:-0.5px;margin:0;'>EduCaps Lite</p>
            <p style='font-size:14px;color:{t["subtext"]};margin-top:4px;'>Smart Study Portal</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"<div style='background:{t['card']};border:1px solid {t['border']};"
                    f"border-radius:20px;padding:30px 26px;box-shadow:0 4px 20px rgba(0,0,0,0.07);'>",
                    unsafe_allow_html=True)

        choice = st.radio("mode", ["Login", "Sign up", "Reset Password"],
                          horizontal=True, label_visibility="collapsed")

        # ── LOGIN ──
        if choice == "Login":
            st.markdown("<div class='field-label'>Username</div>", unsafe_allow_html=True)
            username = st.text_input("u", placeholder="Enter your username", label_visibility="collapsed")
            st.markdown("<div class='field-label'>Password</div>", unsafe_allow_html=True)
            password = st.text_input("p", placeholder="Enter your password",
                                     type="password", label_visibility="collapsed")
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Login to EduCaps →", key="login_btn"):
                if check_login(username.strip(), password):
                    st.session_state.logged_in = True
                    st.session_state.username  = username.strip()
                    stats = get_stats(username.strip())
                    st.session_state.xp    = stats["xp"]
                    st.session_state.level = stats["level"]
                    streak = update_streak(username.strip())
                    st.session_state.streak = streak
                    os.makedirs(os.path.join("data", username.strip()), exist_ok=True)
                    st.success(f"Welcome back, {username}! 🎉")
                    st.rerun()
                else:
                    st.error("Invalid username or password.")

        # ── SIGN UP ──
        elif choice == "Sign up":
            st.markdown("<div class='field-label'>Username</div>", unsafe_allow_html=True)
            nu = st.text_input("nu", placeholder="Choose a username", label_visibility="collapsed")
            st.markdown("<div class='field-label'>Password</div>", unsafe_allow_html=True)
            np_ = st.text_input("np", placeholder="Create password", type="password", label_visibility="collapsed")
            st.markdown("<div class='field-label'>Confirm Password</div>", unsafe_allow_html=True)
            cp = st.text_input("cp", placeholder="Re-enter password", type="password", label_visibility="collapsed")
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Create Account →", key="signup_btn"):
                if nu.strip() == "":
                    st.error("Username cannot be empty.")
                elif np_ != cp:
                    st.error("Passwords do not match.")
                elif len(np_) < 4:
                    st.error("Password must be at least 4 characters.")
                elif create_user(nu.strip(), np_):
                    st.success("Account created! Please login.")
                else:
                    st.error("Username already taken.")

        # ── RESET ──
        else:
            st.markdown("<div class='field-label'>Username</div>", unsafe_allow_html=True)
            ru = st.text_input("ru", placeholder="Your username", label_visibility="collapsed")
            st.markdown("<div class='field-label'>New Password</div>", unsafe_allow_html=True)
            rnp = st.text_input("rnp", placeholder="New password", type="password", label_visibility="collapsed")
            st.markdown("<div class='field-label'>Confirm New Password</div>", unsafe_allow_html=True)
            rcp = st.text_input("rcp", placeholder="Re-enter new password", type="password", label_visibility="collapsed")
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Reset Password →", key="reset_btn"):
                if rnp != rcp:
                    st.error("Passwords do not match.")
                elif update_password(ru.strip(), rnp):
                    st.success("Password updated. Please login.")
                else:
                    st.error("User not found.")

        st.markdown("</div>", unsafe_allow_html=True)
    st.stop()

# ═══════════════════════════════════════════════════════════════════
#  DASHBOARD
# ═══════════════════════════════════════════════════════════════════
username = st.session_state.username
stats    = get_stats(username)
st.session_state.xp     = stats["xp"]
st.session_state.level  = stats["level"]
st.session_state.streak = stats.get("streak", 0)

navbar("Dashboard")

# Welcome + XP bar
xp       = stats["xp"]
level    = stats["level"]
streak   = stats["streak"]
xp_in_level  = xp % 100
xp_pct   = xp_in_level
badges   = json.loads(stats.get("badges") or "[]")

col_welcome, col_xp = st.columns([3, 2])
with col_welcome:
    st.markdown(f"""
    <p class='page-title'>Good day, {username} 👋</p>
    <p class='page-sub'>Level {level} • {xp} XP total • {streak} day streak 🔥</p>
    """, unsafe_allow_html=True)

with col_xp:
    st.markdown(f"""
    <div class='ec-card' style='padding:14px 18px;'>
        <div style='display:flex;justify-content:space-between;margin-bottom:6px;'>
            <span style='font-size:12px;color:{t["subtext"]};font-weight:600;'>Level {level}</span>
            <span style='font-size:12px;color:{t["accent"]};font-weight:600;'>{xp_in_level}/100 XP</span>
        </div>
        <div class='xp-bar-wrap'><div class='xp-bar-fill' style='width:{xp_pct}%;'></div></div>
        <div style='font-size:11px;color:{t["subtext"]};margin-top:6px;'>
            {100 - xp_in_level} XP to Level {level+1}
        </div>
    </div>
    """, unsafe_allow_html=True)

# Stat pills
s1, s2, s3, s4 = st.columns(4)
for col, num, lbl in [
    (s1, stats["total_notes"],   "Notes Saved"),
    (s2, stats["total_quizzes"], "Quizzes Taken"),
    (s3, stats["total_searches"],"Searches Done"),
    (s4, streak,                 "Day Streak 🔥"),
]:
    with col:
        st.markdown(f"""
        <div class='stat-card'>
            <div class='stat-num'>{num}</div>
            <div class='stat-lbl'>{lbl}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Badges row
if badges:
    badge_html = "".join([f"<span class='badge'>{b}</span>" for b in badges])
    st.markdown(f"<div style='margin-bottom:20px;'><b style='font-size:13px;'>Your Badges</b><br>{badge_html}</div>",
                unsafe_allow_html=True)

# Module cards
MODULES = [
    ("📘", "Notes",         "Upload, preview and manage study notes.",       "#1D9E75", "#E1F5EE", "pages/Notes.py",        "btn_notes"),
    ("🤖", "AI Assistant",  "Ask anything. LLaMA 3 via Groq API.",           "#378ADD", "#E6F1FB", "pages/AI_Assistant.py",  "btn_ai"),
    ("🔍", "Smart Search",  "Search inside notes with RAG pipeline.",         "#BA7517", "#FAEEDA", "pages/Smart_Search.py",  "btn_search"),
    ("📤", "Notes Sharing", "Share notes between EduCaps users.",             "#993556", "#FBEAF0", "pages/Notes_Sharing.py", "btn_share"),
    ("🕒", "Timetable",     "Build your personalised study schedule.",        "#534AB7", "#EEEDFE", "pages/Timetable.py",     "btn_tt"),
    ("🏆", "Leaderboard",   "See how you rank against other students.",       "#BA7517", "#FAEEDA", "pages/Leaderboard.py",   "btn_lb"),
]

st.markdown(f"<p style='font-size:13px;font-weight:600;color:{t['subtext']};text-transform:uppercase;"
            f"letter-spacing:0.5px;margin-bottom:12px;'>Modules</p>", unsafe_allow_html=True)

cols_row1 = st.columns(3)
cols_row2 = st.columns(3)

for i, (icon, title, desc, accent, icon_bg, page, key) in enumerate(MODULES):
    col = cols_row1[i] if i < 3 else cols_row2[i - 3]
    with col:
        st.markdown(f"""
        <div style='background:{t["card"]};border-radius:16px;padding:20px 18px 14px;
            border-top:3px solid {accent};border-left:1px solid {t["border"]};
            border-right:1px solid {t["border"]};border-bottom:1px solid {t["border"]};
            box-shadow:0 2px 8px rgba(0,0,0,0.04);margin-bottom:4px;'>
            <div style='width:44px;height:44px;border-radius:12px;background:{icon_bg};
                display:flex;align-items:center;justify-content:center;font-size:20px;margin-bottom:12px;'>{icon}</div>
            <div style='font-family:Sora,sans-serif;font-size:14px;font-weight:600;
                color:{t["text"]};margin-bottom:4px;'>{title}</div>
            <div style='font-size:12px;color:{t["subtext"]};margin-bottom:14px;line-height:1.5;'>{desc}</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button(f"Open {title}", key=key):
            st.switch_page(page)

# Logout
st.markdown("<br>", unsafe_allow_html=True)
_, lc, _ = st.columns([2, 1, 2])
with lc:
    st.markdown("<div class='outline-btn'>", unsafe_allow_html=True)
    if st.button("🚪 Logout", key="logout"):
        for k in ["logged_in", "username", "xp", "level", "streak"]:
            st.session_state.pop(k, None)
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
