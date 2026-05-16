import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from db import get_user_notes, get_note_data, add_xp
from theme import inject_global_css, get_theme, navbar, require_login

st.set_page_config(page_title="Smart Search • EduCaps", page_icon="🔍", layout="wide",
                   initial_sidebar_state="collapsed")

inject_global_css()
require_login()
t = get_theme()
navbar("Smart Search")

username = st.session_state.username

def extract_pdf_text(file_data):
    try:
        import fitz, io
        doc  = fitz.open(stream=file_data, filetype="pdf")
        return "".join(page.get_text() for page in doc)
    except ImportError:
        return "[pymupdf not installed: pip install pymupdf]"
    except Exception as e:
        return f"[PDF error: {e}]"

def call_groq(messages):
    try:
        from groq import Groq
        api_key = st.secrets.get("GROQ_API_KEY", os.environ.get("GROQ_API_KEY", ""))
        if not api_key:
            return "⚠️ GROQ_API_KEY not set."
        client = Groq(api_key=api_key)
        resp = client.chat.completions.create(model="llama-3.1-8b-instant", messages=messages, max_tokens=800)
        return resp.choices[0].message.content
    except Exception as e:
        return f"⚠️ Error: {e}"

def simple_search(text, query):
    """Fallback keyword search that returns relevant paragraphs."""
    query_words = query.lower().split()
    paragraphs  = [p.strip() for p in text.split("\n") if len(p.strip()) > 40]
    scored = []
    for para in paragraphs:
        score = sum(1 for w in query_words if w in para.lower())
        if score > 0:
            scored.append((score, para))
    scored.sort(reverse=True)
    return [p for _, p in scored[:5]]

# ── UI ───────────────────────────────────────────────────────────
st.markdown("<p class='page-title'>🔍 Smart Search</p>", unsafe_allow_html=True)
st.markdown("<p class='page-sub'>Ask questions about your uploaded notes. AI finds the answer.</p>",
            unsafe_allow_html=True)

notes = get_user_notes(username)
if not notes:
    st.markdown(f"""
    <div class='ec-card' style='text-align:center;padding:40px;'>
        <div style='font-size:40px;margin-bottom:10px;'>📂</div>
        <p style='color:{t["subtext"]};'>No notes yet. Upload from the Notes module.</p>
    </div>""", unsafe_allow_html=True)
    st.stop()

# Note selector
options = {f"{n['filename']} ({n['subject']})": n["id"] for n in notes}

# Pre-select if coming from Notes page
default_idx = 0
if "search_note_id" in st.session_state:
    for i, nid in enumerate(options.values()):
        if nid == st.session_state["search_note_id"]:
            default_idx = i
            break
    del st.session_state["search_note_id"]

st.markdown("<div class='field-label'>Select note to search in</div>", unsafe_allow_html=True)
selected = st.selectbox("search_sel", list(options.keys()), index=default_idx,
                        label_visibility="collapsed")
note_id = options[selected]

# Search mode
search_mode = st.radio("search_mode", ["🤖 AI Answer (Groq)", "🔑 Keyword Match"],
                       horizontal=True, label_visibility="collapsed")

st.markdown("<div class='field-label'>Your Question</div>", unsafe_allow_html=True)
c1, c2 = st.columns([6, 1])
with c1:
    query = st.text_input("search_q", placeholder="e.g. What is a binary tree?",
                          label_visibility="collapsed")
with c2:
    search_btn = st.button("Search →", key="do_search")

if search_btn and query.strip():
    nd = get_note_data(note_id)
    if not nd or not nd["file_data"]:
        st.error("Could not read note data.")
    else:
        with st.spinner("Searching..."):
            full_text = extract_pdf_text(nd["file_data"])

        if "AI Answer" in search_mode:
            context = full_text[:5000]
            prompt  = f"""Use the following study material to answer the question clearly and concisely.
If the answer is not in the text, say so.

Study material:
{context}

Question: {query}"""
            with st.spinner("AI is reading your notes..."):
                answer = call_groq([
                    {"role": "system", "content": "You are a helpful academic tutor. Answer based only on the provided material."},
                    {"role": "user",   "content": prompt}
                ])
            add_xp(username, 5, "smart search")
            st.session_state.xp = st.session_state.get("xp", 0) + 5

            st.markdown(f"""
            <div class='ec-card'>
                <div style='font-size:12px;font-weight:600;color:{t["accent"]};margin-bottom:10px;'>
                    🤖 AI Answer &nbsp;<span class='ec-tag'>+5 XP</span>
                </div>
                <div style='font-size:14px;line-height:1.8;white-space:pre-wrap;'>{answer}</div>
                <div style='margin-top:12px;font-size:12px;color:{t["subtext"]};'>
                    Searched in: <b>{nd["filename"]}</b>
                </div>
            </div>""", unsafe_allow_html=True)

        else:
            results = simple_search(full_text, query)
            if results:
                st.markdown(f"<p style='font-size:13px;color:{t['subtext']};'>"
                            f"Found {len(results)} relevant paragraph(s):</p>", unsafe_allow_html=True)
                for i, para in enumerate(results):
                    highlighted = para
                    for word in query.split():
                        highlighted = highlighted.replace(
                            word, f"<mark style='background:#9FE1CB;border-radius:3px;padding:0 2px;'>{word}</mark>"
                        )
                    st.markdown(f"""
                    <div class='ec-card' style='margin-bottom:8px;'>
                        <div style='font-size:11px;color:{t["subtext"]};margin-bottom:4px;'>Result {i+1}</div>
                        <div style='font-size:14px;line-height:1.7;'>{highlighted}</div>
                    </div>""", unsafe_allow_html=True)
            else:
                st.warning("No matching content found. Try different keywords or use AI Answer mode.")

# Recent searches hint
st.markdown("<br>", unsafe_allow_html=True)
st.markdown(f"""
<div class='ec-card' style='padding:14px 18px;'>
    <div style='font-size:12px;font-weight:600;color:{t["subtext"]};margin-bottom:8px;'>💡 Search Tips</div>
    <div style='font-size:13px;color:{t["subtext"]};line-height:1.8;'>
        • Use <b>AI Answer</b> mode for conceptual questions<br>
        • Use <b>Keyword Match</b> for finding specific terms<br>
        • The more specific your question, the better the result<br>
        • Each search earns you <b>+5 XP</b>
    </div>
</div>""", unsafe_allow_html=True)
