import streamlit as st
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from db import get_user_notes, get_note_data, save_quiz_result, add_xp
from theme import inject_global_css, get_theme, navbar, require_login

st.set_page_config(page_title="AI Assistant • EduCaps", page_icon="🤖", layout="wide",
                   initial_sidebar_state="collapsed")

inject_global_css()
require_login()
t = get_theme()
navbar("AI Assistant")

username = st.session_state.username

# ── Groq API helper ──────────────────────────────────────────────
def call_groq(messages, model="llama-3.1-8b-instant"):
    try:
        from groq import Groq
        api_key = st.secrets.get("GROQ_API_KEY", os.environ.get("GROQ_API_KEY", ""))
        if not api_key:
            return "⚠️ GROQ_API_KEY not set. Add it to .streamlit/secrets.toml"
        client = Groq(api_key=api_key)
        resp = client.chat.completions.create(model=model, messages=messages, max_tokens=1500)
        return resp.choices[0].message.content
    except ImportError:
        return "⚠️ groq package not installed. Run: pip install groq"
    except Exception as e:
        return f"⚠️ API error: {e}"

def extract_pdf_text(file_data, max_chars=6000):
    try:
        import fitz
        import io
        doc = fitz.open(stream=file_data, filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text()
        return text[:max_chars]
    except ImportError:
        return "[Install pymupdf: pip install pymupdf]"
    except Exception as e:
        return f"[PDF read error: {e}]"

# ── Page header ──────────────────────────────────────────────────
st.markdown("<p class='page-title'>🤖 AI Assistant</p>", unsafe_allow_html=True)
st.markdown("<p class='page-sub'>Chat, summarize notes, or generate quizzes powered by LLaMA 3.</p>",
            unsafe_allow_html=True)

# Mode tabs
mode = st.radio("ai_mode", ["💬 Chat", "📝 Summarize Note", "❓ Quiz Generator"],
                horizontal=True, label_visibility="collapsed")

# ════════════════════════════════════════════════════════════════
#  💬 CHAT
# ════════════════════════════════════════════════════════════════
if mode == "💬 Chat":
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Render chat history
    for msg in st.session_state.chat_history:
        role_color = t["accent"] if msg["role"] == "assistant" else t["text"]
        role_label = "🤖 EduCaps AI" if msg["role"] == "assistant" else f"👤 {username}"
        align = "left" if msg["role"] == "assistant" else "right"
        bg    = t["stat_bg"] if msg["role"] == "assistant" else t["tag_bg"]
        st.markdown(f"""
        <div style='text-align:{align};margin:8px 0;'>
            <span style='font-size:11px;color:{t["subtext"]};'>{role_label}</span><br>
            <span style='display:inline-block;background:{bg};border:1px solid {t["border"]};
                border-radius:12px;padding:10px 16px;font-size:14px;color:{t["text"]};
                max-width:70%;text-align:left;line-height:1.6;'>{msg["content"]}</span>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2 = st.columns([6, 1])
    with c1:
        user_input = st.text_input("chat_input", placeholder="Ask anything study-related...",
                                   label_visibility="collapsed")
    with c2:
        send = st.button("Send →", key="chat_send")

    if send and user_input.strip():
        st.session_state.chat_history.append({"role": "user", "content": user_input.strip()})
        messages = [{"role": "system", "content":
                     "You are EduCaps AI, a helpful academic study assistant. "
                     "Answer clearly, concisely and in a student-friendly way."}]
        messages += [{"role": m["role"], "content": m["content"]}
                     for m in st.session_state.chat_history[-10:]]
        with st.spinner("Thinking..."):
            reply = call_groq(messages)
        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        add_xp(username, 5, "chat query")
        st.rerun()

    if st.button("🗑 Clear Chat", key="clear_chat"):
        st.session_state.chat_history = []
        st.rerun()

# ════════════════════════════════════════════════════════════════
#  📝 SUMMARIZE NOTE
# ════════════════════════════════════════════════════════════════
elif mode == "📝 Summarize Note":
    notes = get_user_notes(username)
    if not notes:
        st.info("Upload a note first in the Notes module.")
    else:
        options = {f"{n['filename']} ({n['subject']})": n["id"] for n in notes}
        st.markdown("<div class='field-label'>Select a note</div>", unsafe_allow_html=True)
        selected = st.selectbox("sel_note", list(options.keys()), label_visibility="collapsed")
        note_id  = options[selected]

        col_a, col_b = st.columns(2)
        with col_a:
            length = st.radio("sum_len", ["Short (3-5 bullets)", "Detailed (full summary)"],
                              horizontal=True, label_visibility="collapsed")
        with col_b:
            if st.button("📝 Generate Summary", key="gen_sum"):
                nd = get_note_data(note_id)
                if nd and nd["file_data"]:
                    with st.spinner("Reading PDF and summarizing..."):
                        pdf_text = extract_pdf_text(nd["file_data"])
                        style = "3-5 key bullet points" if "Short" in length else "a detailed structured summary with headings"
                        prompt = f"Summarize the following study material as {style}:\n\n{pdf_text}"
                        summary = call_groq([
                            {"role": "system", "content": "You are an expert academic summarizer."},
                            {"role": "user",   "content": prompt}
                        ])
                    add_xp(username, 15, "summarize")
                    st.session_state.xp = st.session_state.get("xp", 0) + 15
                    st.markdown(f"""
                    <div class='ec-card'>
                        <div style='font-size:13px;font-weight:600;color:{t["accent"]};margin-bottom:10px;'>
                            📝 Summary — {nd["filename"]} <span style='float:right;color:{t["subtext"]};font-weight:400;'>+15 XP</span>
                        </div>
                        <div style='font-size:14px;line-height:1.8;white-space:pre-wrap;'>{summary}</div>
                    </div>""", unsafe_allow_html=True)
                else:
                    st.error("Could not read file data.")

# ════════════════════════════════════════════════════════════════
#  ❓ QUIZ GENERATOR
# ════════════════════════════════════════════════════════════════
else:
    notes = get_user_notes(username)
    if not notes:
        st.info("Upload a note first in the Notes module.")
    else:
        options = {f"{n['filename']} ({n['subject']})": n["id"] for n in notes}
        st.markdown("<div class='field-label'>Select note for quiz</div>", unsafe_allow_html=True)
        selected   = st.selectbox("quiz_note", list(options.keys()), label_visibility="collapsed")
        note_id    = options[selected]
        subject_nm = notes[[n["id"] for n in notes].index(note_id)]["subject"]

        c_a, c_b = st.columns(2)
        with c_a:
            num_q = st.slider("Number of questions", 3, 10, 5)
        with c_b:
            difficulty = st.radio("Difficulty", ["Easy", "Medium", "Hard"],
                                  horizontal=True, label_visibility="collapsed")

        if st.button("🎯 Generate Quiz", key="gen_quiz"):
            nd = get_note_data(note_id)
            if nd and nd["file_data"]:
                with st.spinner("Generating quiz questions..."):
                    pdf_text = extract_pdf_text(nd["file_data"])
                    prompt = f"""Generate exactly {num_q} {difficulty.lower()} multiple-choice questions from the text below.
Return ONLY a valid JSON array like this (no extra text):
[
  {{
    "question": "...",
    "options": ["A) ...", "B) ...", "C) ...", "D) ..."],
    "answer": "A) ..."
  }}
]
Text: {pdf_text}"""
                    raw = call_groq([
                        {"role": "system", "content": "Return only valid JSON. No markdown, no explanation."},
                        {"role": "user",   "content": prompt}
                    ])
                try:
                    clean = re.sub(r"```json|```", "", raw).strip()
                    questions = json.loads(clean)
                    st.session_state["quiz_questions"] = questions
                    st.session_state["quiz_subject"]   = subject_nm
                    st.session_state["quiz_answers"]   = {}
                    st.session_state["quiz_submitted"]  = False
                except Exception:
                    st.error("Could not parse quiz. Try again.")
                    st.code(raw)

        # Render quiz
        if st.session_state.get("quiz_questions") and not st.session_state.get("quiz_submitted"):
            questions = st.session_state["quiz_questions"]
            st.markdown(f"<br><p style='font-size:15px;font-weight:700;'>Answer all {len(questions)} questions:</p>",
                        unsafe_allow_html=True)
            for i, q in enumerate(questions):
                st.markdown(f"<div class='ec-card' style='margin-bottom:10px;'>"
                            f"<b>Q{i+1}. {q['question']}</b></div>", unsafe_allow_html=True)
                ans = st.radio(f"q_{i}", q["options"], key=f"quiz_opt_{i}", label_visibility="collapsed")
                st.session_state["quiz_answers"][i] = ans

            if st.button("✅ Submit Quiz", key="submit_quiz"):
                questions = st.session_state["quiz_questions"]
                answers   = st.session_state["quiz_answers"]
                score     = sum(1 for i, q in enumerate(questions) if answers.get(i) == q["answer"])
                total     = len(questions)
                xp_earned = save_quiz_result(username, st.session_state["quiz_subject"], score, total)
                st.session_state["quiz_score"]     = score
                st.session_state["quiz_total"]     = total
                st.session_state["quiz_xp"]        = xp_earned
                st.session_state["quiz_submitted"]  = True
                st.session_state.xp = st.session_state.get("xp", 0) + xp_earned
                st.rerun()

        if st.session_state.get("quiz_submitted"):
            score = st.session_state["quiz_score"]
            total = st.session_state["quiz_total"]
            xp_e  = st.session_state["quiz_xp"]
            pct   = round(score / total * 100)
            color = t["accent"] if pct >= 60 else t["danger"]
            st.markdown(f"""
            <div class='ec-card' style='text-align:center;padding:30px;'>
                <div style='font-size:48px;margin-bottom:8px;'>{"🏆" if pct>=80 else "✅" if pct>=60 else "📚"}</div>
                <div style='font-family:Sora,sans-serif;font-size:28px;font-weight:700;color:{color};'>{pct}%</div>
                <div style='color:{t["subtext"]};margin-top:4px;'>{score} / {total} correct</div>
                <div style='margin-top:12px;'>
                    <span class='ec-tag'>+{xp_e} XP earned</span>
                </div>
            </div>""", unsafe_allow_html=True)

            questions = st.session_state.get("quiz_questions", [])
            answers   = st.session_state.get("quiz_answers", {})
            if questions:
                st.markdown("<br><b>Review:</b>", unsafe_allow_html=True)
                for i, q in enumerate(questions):
                    user_ans   = answers.get(i, "")
                    correct_ans = q["answer"]
                    is_correct = user_ans == correct_ans
                    icon  = "✅" if is_correct else "❌"
                    st.markdown(f"""
                    <div class='ec-card' style='border-left:3px solid {"#1D9E75" if is_correct else "#c0392b"};'>
                        <b>Q{i+1}. {q["question"]}</b><br>
                        <span style='color:{t["subtext"]};font-size:13px;'>Your answer: {user_ans} {icon}</span><br>
                        {"" if is_correct else f'<span style="color:#1D9E75;font-size:13px;">Correct: {correct_ans}</span>'}
                    </div>""", unsafe_allow_html=True)

            if st.button("🔄 New Quiz", key="new_quiz"):
                for k in ["quiz_questions","quiz_answers","quiz_submitted","quiz_score","quiz_total","quiz_xp"]:
                    st.session_state.pop(k, None)
                st.rerun()
