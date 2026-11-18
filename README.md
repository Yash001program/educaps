# 🎓 EduCaps Lite — Smart Study Portal
"A Generative AI-powered smart study portal built with Python and Streamlit."

A Streamlit-based academic portal with AI, gamification, notes management and more.

---

## 🚀 Quick Setup (VS Code)

### 1. Install dependencies
```bash
pip install streamlit groq pymupdf
```

### 2. Add your Groq API key
Open `.streamlit/secrets.toml` and replace:
```
GROQ_API_KEY = "your_groq_api_key_here"
```
Get a free key at: https://console.groq.com/keys

### 3. Run the app
```bash
streamlit run app.py
```

---

## 📁 Project Structure

```
educaps/
├── app.py                   ← Main login + dashboard
├── db.py                    ← SQLite database & helpers
├── theme.py                 ← Shared CSS, dark/light mode, navbar
├── requirements.txt
├── .streamlit/
│   ├── config.toml          ← Streamlit settings
│   └── secrets.toml         ← API keys (never commit this)
├── pages/
│   ├── Notes.py             ← Upload, view, delete notes
│   ├── AI_Assistant.py      ← Chat, summarize, quiz generator
│   ├── Smart_Search.py      ← RAG-style search in notes
│   ├── Notes_Sharing.py     ← Share notes between users
│   ├── Timetable.py         ← Weekly study schedule builder
│   └── Leaderboard.py       ← XP rankings & badges
└── data/
    └── educaps.db           ← Auto-created SQLite database
```

---

## 🎮 Gamification — XP & Badges

| Action              | XP Earned |
|---------------------|-----------|
| Upload a note       | +20 XP    |
| Daily login streak  | +10 XP    |
| Chat with AI        | +5 XP     |
| Smart search        | +5 XP     |
| Summarize note      | +15 XP    |
| Quiz correct answer | +10 XP ea |
| Share a note        | +10 XP    |
| Save timetable      | +20 XP    |

**Badges:**
- 🌱 Seedling — 100 XP
- ⭐ Rising Star — 300 XP
- 🔥 Scholar — 600 XP
- 🏆 Champion — 1000 XP

---

## 🌗 Dark / Light Mode
Toggle with the 🌙 / ☀️ button in the top-right of every page.

---

## 🚢 Deploy to Streamlit Cloud
1. Push this folder to a GitHub repo
2. Go to https://share.streamlit.io
3. Select your repo and set `app.py` as the entry point
4. Add `GROQ_API_KEY` in the Streamlit Cloud secrets panel

## 🛠️ Technologies Used

### Language
- Python 3.x

### Framework & UI
- Streamlit — multi-page web app framework

### AI / Generative AI
- Groq API — LLM inference (LLaMA model)
- RAG (Retrieval-Augmented Generation) — Smart Search over notes

### Database
- SQLite — lightweight local database via `db.py`

### Libraries
- PyMuPDF (`fitz`) — PDF reading and text extraction
- Streamlit Secrets — secure API key management

### Deployment
- Streamlit Cloud

<<<<<<< HEAD

### Tools & Others
- Git & GitHub — version control
- VS Code — development environment

 ### OUTPUTS
  ## Login page
-<img width="1410" height="857" alt="Screenshot 2026-04-28 121516" src="https://github.com/user-attachments/assets/fd7869f0-093c-42d6-8b18-8a78f91e7e06" />

## Dashboard 
<img width="1920" height="1080" alt="Screenshot 2026-04-28 121732" src="https://github.com/user-attachments/assets/f6824dba-6a31-4a70-bb17-4d4a2a3aebdf" />

## AI Assistant 👨🏻‍💼
<img width="1628" height="554" alt="Screenshot 2026-04-28 122740" src="https://github.com/user-attachments/assets/cb4acc6d-007f-4443-ad6b-8fcb9b419302" />

## Gamification👾
<img width="1785" height="692" alt="Screenshot 2026-04-28 122941" src="https://github.com/user-attachments/assets/e3b34549-aaf2-4666-ac2b-cbf792c8bc24" />
=======
### Tools & Others
- Git & GitHub — version control
- VS Code — development environment
>>>>>>> 468a57c (Api restored)
