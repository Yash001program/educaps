import sqlite3
import os
import json
from datetime import date, datetime

DB_PATH = "data/educaps.db"

def get_conn():
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS users (
        username    TEXT PRIMARY KEY,
        password    TEXT NOT NULL,
        created_at  TEXT DEFAULT (datetime('now'))
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS user_stats (
        username        TEXT PRIMARY KEY,
        xp              INTEGER DEFAULT 0,
        level           INTEGER DEFAULT 1,
        streak          INTEGER DEFAULT 0,
        last_login      TEXT,
        total_quizzes   INTEGER DEFAULT 0,
        total_notes     INTEGER DEFAULT 0,
        total_searches  INTEGER DEFAULT 0,
        badges          TEXT DEFAULT '[]',
        FOREIGN KEY(username) REFERENCES users(username)
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS notes (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        owner       TEXT NOT NULL,
        filename    TEXT NOT NULL,
        subject     TEXT DEFAULT 'General',
        file_data   BLOB,
        uploaded_at TEXT DEFAULT (datetime('now')),
        FOREIGN KEY(owner) REFERENCES users(username)
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS shared_notes (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        note_id     INTEGER,
        from_user   TEXT,
        to_user     TEXT,
        shared_at   TEXT DEFAULT (datetime('now')),
        FOREIGN KEY(note_id) REFERENCES notes(id)
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS quiz_history (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        username    TEXT,
        subject     TEXT,
        score       INTEGER,
        total       INTEGER,
        taken_at    TEXT DEFAULT (datetime('now')),
        FOREIGN KEY(username) REFERENCES users(username)
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS timetable (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        username    TEXT,
        day         TEXT,
        subject     TEXT,
        time_slot   TEXT,
        FOREIGN KEY(username) REFERENCES users(username)
    )""")

    conn.commit()
    conn.close()

# ── User helpers ──────────────────────────────────────────────────
def create_user(username, password):
    conn = get_conn()
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (username, password) VALUES (?,?)", (username, password))
        c.execute("INSERT INTO user_stats (username) VALUES (?)", (username,))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def check_login(username, password):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    row = c.fetchone()
    conn.close()
    return row is not None

def update_password(username, new_password):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT username FROM users WHERE username=?", (username,))
    if not c.fetchone():
        conn.close()
        return False
    c.execute("UPDATE users SET password=? WHERE username=?", (new_password, username))
    conn.commit()
    conn.close()
    return True

# ── Stats / Gamification ─────────────────────────────────────────
def get_stats(username):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM user_stats WHERE username=?", (username,))
    row = c.fetchone()
    conn.close()
    if row:
        return dict(row)
    return {"xp":0,"level":1,"streak":0,"total_quizzes":0,"total_notes":0,"total_searches":0,"badges":"[]"}

def add_xp(username, amount, reason=""):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT xp, level, badges FROM user_stats WHERE username=?", (username,))
    row = c.fetchone()
    if not row:
        conn.close()
        return
    xp    = row["xp"] + amount
    level = max(1, xp // 100 + 1)
    badges = json.loads(row["badges"] or "[]")

    # Badge logic
    if xp >= 100  and "🌱 Seedling"    not in badges: badges.append("🌱 Seedling")
    if xp >= 300  and "⭐ Rising Star"  not in badges: badges.append("⭐ Rising Star")
    if xp >= 600  and "🔥 Scholar"      not in badges: badges.append("🔥 Scholar")
    if xp >= 1000 and "🏆 Champion"     not in badges: badges.append("🏆 Champion")

    c.execute("""UPDATE user_stats SET xp=?, level=?, badges=? WHERE username=?""",
              (xp, level, json.dumps(badges), username))
    conn.commit()
    conn.close()
    return xp, level

def update_streak(username):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT streak, last_login FROM user_stats WHERE username=?", (username,))
    row = c.fetchone()
    if not row:
        conn.close()
        return 0
    today = str(date.today())
    last  = row["last_login"]
    streak = row["streak"]
    if last == today:
        conn.close()
        return streak
    from datetime import timedelta
    yesterday = str(date.today() - timedelta(days=1))
    streak = streak + 1 if last == yesterday else 1
    c.execute("UPDATE user_stats SET streak=?, last_login=? WHERE username=?", (streak, today, username))
    conn.commit()
    conn.close()
    add_xp(username, 10, "daily login")
    return streak

def get_leaderboard():
    conn = get_conn()
    c = conn.cursor()
    c.execute("""SELECT username, xp, level, streak, total_quizzes, badges
                 FROM user_stats ORDER BY xp DESC LIMIT 20""")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows

# ── Notes ────────────────────────────────────────────────────────
def save_note(owner, filename, subject, file_data):
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO notes (owner, filename, subject, file_data) VALUES (?,?,?,?)",
              (owner, filename, subject, file_data))
    c.execute("UPDATE user_stats SET total_notes = total_notes+1 WHERE username=?", (owner,))
    conn.commit()
    conn.close()

def get_user_notes(username):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT id, filename, subject, uploaded_at FROM notes WHERE owner=? ORDER BY uploaded_at DESC",
              (username,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows

def get_note_data(note_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT filename, subject, file_data FROM notes WHERE id=?", (note_id,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None

def delete_note(note_id, owner):
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM notes WHERE id=? AND owner=?", (note_id, owner))
    conn.commit()
    conn.close()

def share_note(note_id, from_user, to_user):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT username FROM users WHERE username=?", (to_user,))
    if not c.fetchone():
        conn.close()
        return False
    c.execute("INSERT INTO shared_notes (note_id,from_user,to_user) VALUES (?,?,?)",
              (note_id, from_user, to_user))
    conn.commit()
    conn.close()
    return True

def get_shared_with_me(username):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""SELECT n.id, n.filename, n.subject, s.from_user, s.shared_at
                 FROM shared_notes s JOIN notes n ON s.note_id=n.id
                 WHERE s.to_user=? ORDER BY s.shared_at DESC""", (username,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows

# ── Quiz history ─────────────────────────────────────────────────
def save_quiz_result(username, subject, score, total):
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO quiz_history (username,subject,score,total) VALUES (?,?,?,?)",
              (username, subject, score, total))
    c.execute("UPDATE user_stats SET total_quizzes=total_quizzes+1 WHERE username=?", (username,))
    conn.commit()
    conn.close()
    xp_earned = score * 10
    add_xp(username, xp_earned, "quiz")
    return xp_earned

def get_quiz_history(username):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""SELECT subject, score, total, taken_at FROM quiz_history
                 WHERE username=? ORDER BY taken_at DESC LIMIT 20""", (username,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows

# ── Timetable ────────────────────────────────────────────────────
def save_timetable(username, entries):
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM timetable WHERE username=?", (username,))
    for e in entries:
        c.execute("INSERT INTO timetable (username,day,subject,time_slot) VALUES (?,?,?,?)",
                  (username, e["day"], e["subject"], e["time_slot"]))
    conn.commit()
    conn.close()

def get_timetable(username):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT day,subject,time_slot FROM timetable WHERE username=? ORDER BY day,time_slot",
              (username,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows
