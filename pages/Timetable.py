import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from db import save_timetable, get_timetable, add_xp
from theme import inject_global_css, get_theme, navbar, require_login

st.set_page_config(page_title="Timetable • EduCaps", page_icon="🕒", layout="wide",
                   initial_sidebar_state="collapsed")

inject_global_css()
require_login()
t = get_theme()
navbar("Timetable")

username = st.session_state.username

DAYS  = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
SLOTS = ["6:00 AM","7:00 AM","8:00 AM","9:00 AM","10:00 AM","11:00 AM",
         "12:00 PM","1:00 PM","2:00 PM","3:00 PM","4:00 PM","5:00 PM",
         "6:00 PM","7:00 PM","8:00 PM","9:00 PM","10:00 PM"]

ACCENT_COLORS = ["#1D9E75","#378ADD","#BA7517","#993556","#534AB7","#5a7a1a","#c0392b"]
DAY_COLORS    = dict(zip(DAYS, ACCENT_COLORS))

st.markdown("<p class='page-title'>🕒 Study Timetable</p>", unsafe_allow_html=True)
st.markdown("<p class='page-sub'>Build your personalised weekly study schedule.</p>",
            unsafe_allow_html=True)

tab_build, tab_view = st.tabs(["➕ Build Schedule", "📅 View Schedule"])

# ── BUILD ────────────────────────────────────────────────────────
with tab_build:
    st.markdown(f"<p style='font-size:13px;color:{t['subtext']};margin-bottom:16px;'>"
                f"Add study slots for each day. Save when done to earn XP.</p>", unsafe_allow_html=True)

    if "tt_entries" not in st.session_state:
        st.session_state.tt_entries = []

    col_day, col_slot, col_subj, col_add = st.columns([2, 2, 3, 1])
    with col_day:
        st.markdown("<div class='field-label'>Day</div>", unsafe_allow_html=True)
        day = st.selectbox("tt_day", DAYS, label_visibility="collapsed")
    with col_slot:
        st.markdown("<div class='field-label'>Time slot</div>", unsafe_allow_html=True)
        slot = st.selectbox("tt_slot", SLOTS, label_visibility="collapsed")
    with col_subj:
        st.markdown("<div class='field-label'>Subject</div>", unsafe_allow_html=True)
        subj = st.text_input("tt_subj", placeholder="e.g. Data Structures", label_visibility="collapsed")
    with col_add:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Add ＋", key="tt_add"):
            if subj.strip():
                st.session_state.tt_entries.append({"day": day, "time_slot": slot, "subject": subj.strip()})
                st.rerun()

    # Show pending entries
    if st.session_state.tt_entries:
        st.markdown(f"<p style='font-size:13px;color:{t['subtext']};margin-top:16px;'>"
                    f"{len(st.session_state.tt_entries)} slot(s) pending:</p>", unsafe_allow_html=True)
        for i, e in enumerate(st.session_state.tt_entries):
            c1, c2 = st.columns([6, 1])
            with c1:
                color = DAY_COLORS.get(e["day"], t["accent"])
                st.markdown(f"""
                <div style='background:{t["card"]};border:1px solid {t["border"]};border-left:3px solid {color};
                    border-radius:10px;padding:10px 16px;margin-bottom:6px;'>
                    <span style='font-weight:600;color:{color};'>{e["day"]}</span>
                    &nbsp;•&nbsp; {e["time_slot"]}
                    &nbsp;•&nbsp; <span style='color:{t["text"]};'>{e["subject"]}</span>
                </div>""", unsafe_allow_html=True)
            with c2:
                if st.button("✕", key=f"rm_{i}"):
                    st.session_state.tt_entries.pop(i)
                    st.rerun()

        c_save, c_clear = st.columns(2)
        with c_save:
            if st.button("💾 Save Timetable", key="tt_save"):
                save_timetable(username, st.session_state.tt_entries)
                add_xp(username, 20, "timetable saved")
                st.session_state.xp = st.session_state.get("xp", 0) + 20
                st.success("✅ Timetable saved! +20 XP")
                st.session_state.tt_entries = []
                st.rerun()
        with c_clear:
            st.markdown("<div class='outline-btn'>", unsafe_allow_html=True)
            if st.button("🗑 Clear All", key="tt_clear"):
                st.session_state.tt_entries = []
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

# ── VIEW ─────────────────────────────────────────────────────────
with tab_view:
    rows = get_timetable(username)
    if not rows:
        st.markdown(f"""
        <div class='ec-card' style='text-align:center;padding:40px;'>
            <div style='font-size:36px;margin-bottom:10px;'>📆</div>
            <p style='color:{t["subtext"]};'>No timetable saved yet. Build one above!</p>
        </div>""", unsafe_allow_html=True)
    else:
        # Group by day
        by_day = {d: [] for d in DAYS}
        for r in rows:
            by_day[r["day"]].append(r)

        for day in DAYS:
            entries = by_day[day]
            if not entries:
                continue
            color = DAY_COLORS.get(day, t["accent"])
            st.markdown(f"""
            <div style='font-family:Sora,sans-serif;font-size:14px;font-weight:700;
                color:{color};margin:16px 0 8px;letter-spacing:0.2px;'>{day}</div>""",
                        unsafe_allow_html=True)
            for e in sorted(entries, key=lambda x: x["time_slot"]):
                st.markdown(f"""
                <div style='background:{t["card"]};border:1px solid {t["border"]};
                    border-left:3px solid {color};border-radius:10px;
                    padding:10px 16px;margin-bottom:6px;display:flex;justify-content:space-between;'>
                    <span style='font-weight:600;color:{t["text"]};'>{e["subject"]}</span>
                    <span style='color:{t["subtext"]};font-size:13px;'>{e["time_slot"]}</span>
                </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🗑 Clear Timetable", key="tt_del_all"):
            save_timetable(username, [])
            st.success("Timetable cleared.")
            st.rerun()
