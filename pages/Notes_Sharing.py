import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from db import get_user_notes, get_note_data, share_note, get_shared_with_me, add_xp
from theme import inject_global_css, get_theme, navbar, require_login

st.set_page_config(page_title="Notes Sharing • EduCaps", page_icon="📤", layout="wide",
                   initial_sidebar_state="collapsed")

inject_global_css()
require_login()
t = get_theme()
navbar("Sharing")

username = st.session_state.username

st.markdown("<p class='page-title'>📤 Notes Sharing</p>", unsafe_allow_html=True)
st.markdown("<p class='page-sub'>Share your notes with other EduCaps users and receive theirs.</p>",
            unsafe_allow_html=True)

tab_send, tab_recv = st.tabs(["📨 Share My Notes", "📥 Received Notes"])

# ── SHARE ───────────────────────────────────────────────────────
with tab_send:
    my_notes = get_user_notes(username)

    if not my_notes:
        st.info("You have no notes to share. Upload notes first.")
    else:
        options = {f"{n['filename']} ({n['subject']})": n["id"] for n in my_notes}
        st.markdown("<div class='field-label'>Select note to share</div>", unsafe_allow_html=True)
        selected  = st.selectbox("share_sel", list(options.keys()), label_visibility="collapsed")
        note_id   = options[selected]

        st.markdown("<div class='field-label'>Recipient username</div>", unsafe_allow_html=True)
        recipient = st.text_input("recipient", placeholder="Enter their EduCaps username",
                                  label_visibility="collapsed")

        if st.button("📤 Share Note", key="share_btn"):
            if recipient.strip() == username:
                st.error("You can't share with yourself.")
            elif recipient.strip() == "":
                st.error("Enter a recipient username.")
            else:
                success = share_note(note_id, username, recipient.strip())
                if success:
                    add_xp(username, 10, "shared note")
                    st.success(f"✅ Note shared with {recipient}! +10 XP")
                else:
                    st.error(f"User '{recipient}' not found.")

        # Notes I've shared
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f"<p style='font-size:13px;font-weight:600;color:{t['subtext']};'>Your notes available to share:</p>",
                    unsafe_allow_html=True)
        for note in my_notes:
            st.markdown(f"""
            <div class='ec-card' style='padding:12px 16px;margin-bottom:6px;display:flex;justify-content:space-between;'>
                <div>
                    <span style='font-size:14px;font-weight:600;color:{t["text"]};'>{note["filename"]}</span>
                    <br><span class='ec-tag'>{note["subject"]}</span>
                    <span style='font-size:12px;color:{t["subtext"]};margin-left:8px;'>{note["uploaded_at"][:10]}</span>
                </div>
            </div>""", unsafe_allow_html=True)

# ── RECEIVED ────────────────────────────────────────────────────
with tab_recv:
    received = get_shared_with_me(username)

    if not received:
        st.markdown(f"""
        <div class='ec-card' style='text-align:center;padding:40px;'>
            <div style='font-size:36px;margin-bottom:10px;'>📭</div>
            <p style='color:{t["subtext"]};'>No notes received yet.</p>
        </div>""", unsafe_allow_html=True)
    else:
        st.markdown(f"<p style='font-size:13px;color:{t['subtext']};'>{len(received)} note(s) shared with you:</p>",
                    unsafe_allow_html=True)
        for note in received:
            c1, c2 = st.columns([5, 1.5])
            with c1:
                st.markdown(f"""
                <div style='padding:10px 0;'>
                    <div style='font-weight:600;font-size:14px;color:{t["text"]};'>{note["filename"]}</div>
                    <div style='font-size:12px;color:{t["subtext"]};margin-top:3px;'>
                        <span class='ec-tag'>{note["subject"]}</span>
                        &nbsp; From <b>{note["from_user"]}</b> &nbsp; • &nbsp; {note["shared_at"][:10]}
                    </div>
                </div>""", unsafe_allow_html=True)
            with c2:
                nd = get_note_data(note["id"])
                if nd and nd["file_data"]:
                    st.download_button(
                        "⬇ Download",
                        data=nd["file_data"],
                        file_name=note["filename"],
                        mime="application/pdf",
                        key=f"recv_dl_{note['id']}"
                    )
            st.markdown(f"<hr style='border:none;border-top:1px solid {t['border']};margin:4px 0;'>",
                        unsafe_allow_html=True)
