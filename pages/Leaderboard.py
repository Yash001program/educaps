import streamlit as st
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from db import get_leaderboard
from theme import inject_global_css, get_theme, navbar, require_login

st.set_page_config(page_title="Leaderboard • EduCaps", page_icon="🏆", layout="wide",
                   initial_sidebar_state="collapsed")

inject_global_css()
require_login()
t = get_theme()
navbar("Leaderboard")

username = st.session_state.username

st.markdown("<p class='page-title'>🏆 Leaderboard</p>", unsafe_allow_html=True)
st.markdown("<p class='page-sub'>See how you rank against other EduCaps students.</p>",
            unsafe_allow_html=True)

rows = get_leaderboard()

if not rows:
    st.info("No users yet. Be the first to earn XP!")
    st.stop()

# Find current user rank
my_rank = next((i+1 for i, r in enumerate(rows) if r["username"] == username), None)

# My stats card
if my_rank:
    me = next((r for r in rows if r["username"] == username), None)
    if me:
        my_badges = json.loads(me.get("badges") or "[]")
        xp_in_lvl = me["xp"] % 100
        st.markdown(f"""
        <div class='ec-card' style='border:2px solid {t["accent"]};padding:20px 24px;margin-bottom:24px;'>
            <div style='display:flex;justify-content:space-between;align-items:center;'>
                <div>
                    <div style='font-size:12px;color:{t["subtext"]};font-weight:600;
                        text-transform:uppercase;letter-spacing:0.5px;'>Your Ranking</div>
                    <div style='font-family:Sora,sans-serif;font-size:32px;font-weight:700;
                        color:{t["accent"]};'>#{my_rank}</div>
                </div>
                <div style='text-align:right;'>
                    <div style='font-size:13px;color:{t["subtext"]};'>Level {me["level"]} • {me["xp"]} XP</div>
                    <div style='font-size:13px;color:{t["subtext"]};'>{me["streak"]} day streak 🔥</div>
                    <div style='margin-top:6px;'>{"".join(my_badges)}</div>
                </div>
            </div>
            <div class='xp-bar-wrap' style='margin-top:12px;'>
                <div class='xp-bar-fill' style='width:{xp_in_lvl}%;'></div>
            </div>
        </div>""", unsafe_allow_html=True)

# Rank medals
MEDALS = {1: "🥇", 2: "🥈", 3: "🥉"}

for i, row in enumerate(rows):
    rank    = i + 1
    medal   = MEDALS.get(rank, f"#{rank}")
    is_me   = row["username"] == username
    badges  = json.loads(row.get("badges") or "[]")
    xp_pct  = row["xp"] % 100

    border  = f"2px solid {t['accent']}" if is_me else f"1px solid {t['border']}"
    bg      = t["stat_bg"] if is_me else t["card"]
    name_color = t["accent"] if is_me else t["text"]

    st.markdown(f"""
    <div style='background:{bg};border:{border};border-radius:14px;
        padding:16px 20px;margin-bottom:8px;'>
        <div style='display:flex;align-items:center;gap:16px;'>
            <div style='font-size:22px;min-width:36px;text-align:center;'>{medal}</div>
            <div style='flex:1;'>
                <div style='display:flex;justify-content:space-between;align-items:center;'>
                    <span style='font-family:Sora,sans-serif;font-size:15px;
                        font-weight:700;color:{name_color};'>
                        {row["username"]}{" (you)" if is_me else ""}
                    </span>
                    <span style='font-size:13px;color:{t["subtext"]};'>
                        Level {row["level"]} • {row["xp"]} XP • 🔥{row["streak"]}
                    </span>
                </div>
                <div style='margin-top:6px;display:flex;gap:4px;flex-wrap:wrap;'>
                    {"".join([f'<span class="ec-tag">{b}</span>' for b in badges]) if badges else
                     f'<span style="font-size:12px;color:{t["subtext"]};">No badges yet</span>'}
                </div>
                <div class='xp-bar-wrap' style='margin-top:8px;'>
                    <div class='xp-bar-fill' style='width:{xp_pct}%;'></div>
                </div>
            </div>
        </div>
    </div>""", unsafe_allow_html=True)

# How to earn XP
st.markdown("<br>", unsafe_allow_html=True)
st.markdown(f"""
<div class='ec-card' style='padding:18px 22px;'>
    <div style='font-size:13px;font-weight:700;color:{t["text"]};margin-bottom:10px;'>
        💡 How to earn XP
    </div>
    <div style='display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:13px;color:{t["subtext"]};'>
        <div>📘 Upload a note → <b>+20 XP</b></div>
        <div>🔍 Smart search → <b>+5 XP</b></div>
        <div>❓ Quiz correct answer → <b>+10 XP each</b></div>
        <div>📝 Summarize note → <b>+15 XP</b></div>
        <div>📤 Share a note → <b>+10 XP</b></div>
        <div>🕒 Save timetable → <b>+20 XP</b></div>
        <div>💬 Chat with AI → <b>+5 XP</b></div>
        <div>🔥 Daily login → <b>+10 XP</b></div>
    </div>
    <div style='margin-top:14px;font-size:12px;color:{t["subtext"]};'>
        Badges: 🌱 Seedling (100 XP) • ⭐ Rising Star (300 XP) • 🔥 Scholar (600 XP) • 🏆 Champion (1000 XP)
    </div>
</div>""", unsafe_allow_html=True)
