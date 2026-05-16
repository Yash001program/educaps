import streamlit as st
import sys, os, io
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from db import get_user_notes, save_note, get_note_data, delete_note, add_xp
from theme import inject_global_css, get_theme, navbar, require_login

st.set_page_config(page_title="Notes • EduCaps", page_icon="📘", layout="wide",
                   initial_sidebar_state="collapsed")

inject_global_css()
require_login()
t = get_theme()
navbar("Notes")

username = st.session_state.username

# ── PDF preview helper ────────────────────────────────────────────
def render_pdf_preview(file_data, max_pages=5):
    """Convert PDF pages to images using pymupdf and display them."""
    try:
        import fitz  # pymupdf
        doc = fitz.open(stream=file_data, filetype="pdf")
        total_pages = len(doc)
        pages_to_show = min(max_pages, total_pages)

        st.markdown(f"""
        <div style='font-size:12px;color:{t["subtext"]};margin-bottom:10px;'>
            Showing {pages_to_show} of {total_pages} page(s)
        </div>""", unsafe_allow_html=True)

        for page_num in range(pages_to_show):
            page = doc[page_num]
            # Render at 1.5x zoom for good quality
            mat  = fitz.Matrix(1.5, 1.5)
            pix  = page.get_pixmap(matrix=mat)
            img_bytes = pix.tobytes("png")

            st.markdown(f"""
            <div style='font-size:11px;color:{t["subtext"]};
                margin-bottom:4px;font-weight:600;'>Page {page_num + 1}</div>""",
                unsafe_allow_html=True)
            st.image(img_bytes, use_container_width=True)

            if page_num < pages_to_show - 1:
                st.markdown(f"<hr style='border:none;border-top:1px solid {t['border']};margin:12px 0;'>",
                            unsafe_allow_html=True)

        doc.close()

        if total_pages > max_pages:
            st.info(f"Showing first {max_pages} pages. Download to view all {total_pages} pages.")

    except ImportError:
        st.error("pymupdf not installed. Run: pip install pymupdf")
    except Exception as e:
        st.error(f"Could not preview file: {e}")


def render_text_preview(file_data, filename):
    """Preview plain text or show message for unsupported types."""
    try:
        text = file_data.decode("utf-8", errors="replace")
        st.code(text[:3000], language="text")
        if len(text) > 3000:
            st.caption("Showing first 3000 characters.")
    except Exception as e:
        st.error(f"Cannot preview this file type: {e}")


# ── Page header ───────────────────────────────────────────────────
st.markdown("<p class='page-title'>📘 My Notes</p>", unsafe_allow_html=True)
st.markdown("<p class='page-sub'>Upload PDFs or documents, preview them inline, and manage your notes.</p>",
            unsafe_allow_html=True)

# ── Upload section ────────────────────────────────────────────────
with st.expander("➕ Upload a new note", expanded=False):
    st.markdown("<div class='field-label'>Subject</div>", unsafe_allow_html=True)
    subject = st.text_input("subj", placeholder="e.g. Data Structures", label_visibility="collapsed")

    st.markdown("<div class='field-label'>Upload file (PDF or TXT)</div>", unsafe_allow_html=True)
    uploaded = st.file_uploader("note_upload", type=["pdf", "txt"],
                                label_visibility="collapsed")

    if uploaded:
        st.markdown(f"""
        <div style='background:{t["stat_bg"]};border:1px solid {t["border"]};border-radius:10px;
            padding:10px 14px;margin-top:8px;font-size:13px;color:{t["subtext"]};'>
            📎 <b style='color:{t["text"]};'>{uploaded.name}</b>
            &nbsp;•&nbsp; {round(uploaded.size / 1024, 1)} KB
        </div>""", unsafe_allow_html=True)

    if st.button("💾 Save Note", key="save_note_btn"):
        if not uploaded:
            st.error("Please select a file to upload.")
        elif subject.strip() == "":
            st.error("Please enter a subject name.")
        else:
            file_data = uploaded.read()
            save_note(username, uploaded.name, subject.strip(), file_data)
            add_xp(username, 20, "note upload")
            st.session_state.xp = st.session_state.get("xp", 0) + 20
            st.success("✅ Note saved! +20 XP earned.")
            st.rerun()

st.markdown("<br>", unsafe_allow_html=True)

# ── Notes list ────────────────────────────────────────────────────
notes = get_user_notes(username)

if not notes:
    st.markdown(f"""
    <div class='ec-card' style='text-align:center;padding:40px;'>
        <div style='font-size:40px;margin-bottom:12px;'>📂</div>
        <p style='font-size:15px;color:{t["subtext"]};'>No notes yet. Upload your first note above!</p>
    </div>""", unsafe_allow_html=True)

else:
    st.markdown(f"<p style='font-size:13px;color:{t['subtext']};'>{len(notes)} note(s)</p>",
                unsafe_allow_html=True)

    # Track which note is being previewed
    if "preview_note_id" not in st.session_state:
        st.session_state.preview_note_id = None

    for note in notes:
        is_previewing = st.session_state.preview_note_id == note["id"]

        # ── Note row ──
        st.markdown(f"""
        <div style='background:{t["card"]};border:1px solid {t["border"]};
            border-radius:14px;padding:14px 18px;margin-bottom:6px;'>
        """, unsafe_allow_html=True)

        c1, c2, c3, c4, c5 = st.columns([4, 1.5, 1.5, 1.5, 1.5])

        with c1:
            ext  = note["filename"].split(".")[-1].upper()
            icon = "📄" if ext == "PDF" else "📝"
            st.markdown(f"""
            <div style='padding:4px 0;'>
                <div style='font-weight:600;font-size:14px;color:{t["text"]};'>
                    {icon} {note["filename"]}
                </div>
                <div style='font-size:12px;color:{t["subtext"]};margin-top:3px;'>
                    <span class='ec-tag'>{note["subject"]}</span>
                    &nbsp; {note["uploaded_at"][:10]}
                </div>
            </div>""", unsafe_allow_html=True)

        with c2:
            preview_label = "🔼 Close" if is_previewing else "👁 Preview"
            if st.button(preview_label, key=f"prev_{note['id']}"):
                if is_previewing:
                    st.session_state.preview_note_id = None
                else:
                    st.session_state.preview_note_id = note["id"]
                st.rerun()

        with c3:
            nd = get_note_data(note["id"])
            if nd and nd["file_data"]:
                mime = "application/pdf" if note["filename"].endswith(".pdf") else "text/plain"
                st.download_button(
                    "⬇ Download",
                    data=nd["file_data"],
                    file_name=note["filename"],
                    mime=mime,
                    key=f"dl_{note['id']}"
                )

        with c4:
            if st.button("🔍 Search", key=f"search_{note['id']}"):
                st.session_state["search_note_id"] = note["id"]
                st.switch_page("pages/Smart_Search.py")

        with c5:
            st.markdown("<div class='danger-btn'>", unsafe_allow_html=True)
            if st.button("🗑 Delete", key=f"del_{note['id']}"):
                # Close preview if this note was being previewed
                if st.session_state.preview_note_id == note["id"]:
                    st.session_state.preview_note_id = None
                delete_note(note["id"], username)
                st.success("Note deleted.")
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

        # ── Inline Preview Panel ──────────────────────────────────
        if is_previewing:
            nd = get_note_data(note["id"])
            if nd and nd["file_data"]:
                st.markdown(f"""
                <div style='background:{t["stat_bg"]};border:1px solid {t["border"]};
                    border-left:3px solid {t["accent"]};border-radius:14px;
                    padding:20px 24px;margin-bottom:12px;'>
                    <div style='font-family:Sora,sans-serif;font-size:14px;font-weight:700;
                        color:{t["text"]};margin-bottom:14px;'>
                        👁 Preview — {note["filename"]}
                    </div>
                """, unsafe_allow_html=True)

                # Page count control for PDFs
                if note["filename"].lower().endswith(".pdf"):
                    col_pg, _ = st.columns([1, 3])
                    with col_pg:
                        max_pg = st.slider(
                            "Pages to preview",
                            min_value=1, max_value=20, value=3,
                            key=f"pg_slider_{note['id']}"
                        )
                    render_pdf_preview(nd["file_data"], max_pages=max_pg)
                else:
                    render_text_preview(nd["file_data"], note["filename"])

                st.markdown("</div>", unsafe_allow_html=True)
            else:
                st.warning("Could not load file data for preview.")

        st.markdown("<br>", unsafe_allow_html=True)