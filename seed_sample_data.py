"""
Add sample students and questions to the AI Odyssey LMS.

    python seed_sample_data.py           add the sample data (skips students already added)
    python seed_sample_data.py --remove  remove only the sample students and their questions

It never creates or changes the teacher account: the app's first-time setup does that.

Sample student sign-ins (for trying the student view):
    usernames: aarav, diya, rohan, ananya, kabir, meera, arjun, sara
    password for every sample student: sample123
Remove the sample data (or change these passwords) before real students use the app.
"""
import sqlite3
import sys

from werkzeug.security import generate_password_hash

import app as lms

SAMPLE_PASSWORD = "sample123"

# name, username, phone, joined_on, total, done, notes
STUDENTS = [
    ("Aarav Sharma", "aarav", "+91 90000 10001", "2026-10-05", 8, 8,
     "Finished every module. Excellent quiz scores.\nReady for an advanced project on neural networks."),
    ("Diya Patel", "diya", "+91 90000 10002", "2026-10-12", 8, 6,
     "Very curious, asks great questions.\nRevise Module 04 (AI winters) before the next test."),
    ("Rohan Reddy", "rohan", "+91 90000 10003", "2026-10-20", 8, 5,
     "Strong on history modules.\nPractise neural network basics from Module 05."),
    ("Ananya Iyer", "ananya", "+91 90000 10004", "2026-11-02", 8, 4,
     "Good progress. Missed one class in November; catch up with the recording."),
    ("Kabir Singh", "kabir", "+91 90000 10005", "2026-11-15", 8, 3,
     "Enjoys the generative AI topics. Encourage him to try the checkpoint quizzes."),
    ("Meera Nair", "meera", "+91 90000 10006", "2026-11-28", 8, 2,
     ""),
    ("Arjun Verma", "arjun", "+91 90000 10007", "2026-12-08", 8, 1,
     "New student. Started with Module 01 (What Is AI?)."),
    ("Sara Khan", "sara", "+91 90000 10008", "2026-12-18", 8, 0,
     "Joined this week. Welcome call done."),
]

# username, question, created_at, answer (None = still waiting), answered_at
QUESTIONS = [
    ("diya", "What is the difference between AI and machine learning?", "2026-12-20 18:40",
     "AI is the whole field of making machines act smart. Machine learning is one part of AI where the "
     "computer learns its own rules from examples. Look at the four circles in Module 01.", "2026-12-21 09:15"),
    ("rohan", "Why did the AI winters happen? Was it only about money?", "2026-12-21 20:05",
     "Mostly because results did not match the big promises, so funding was cut. Computers were also too "
     "slow and there was not enough data yet.", "2026-12-22 10:30"),
    ("ananya", "How does a chatbot know which word to write next?", "2026-12-22 17:20", None, None),
    ("kabir", "Can AI create music as well as images?", "2026-12-22 21:45", None, None),
    ("arjun", "Do I need to know maths to finish this course?", "2026-12-23 08:10", None, None),
    ("aarav", "What should I learn next after finishing all 8 modules?", "2026-12-19 16:00",
     "Great work finishing! Try a beginner Python course next, then a hands-on machine learning project.",
     "2026-12-19 19:30"),
]


def add(db):
    added = 0
    for name, username, phone, joined, total, done, notes in STUDENTS:
        if db.execute("SELECT 1 FROM users WHERE username=?", (username,)).fetchone():
            continue
        cur = db.execute(
            """INSERT INTO students (name, phone, joined_on, total_classes, classes_done, notes, created_at)
               VALUES (?,?,?,?,?,?,?)""",
            (name, phone, joined, total, done, notes, lms.now_iso()))
        db.execute("INSERT INTO users (username, password_hash, role, student_id) VALUES (?,?, 'student', ?)",
                   (username, generate_password_hash(SAMPLE_PASSWORD), cur.lastrowid))
        added += 1
        for q_user, body, created, answer, answered in QUESTIONS:
            if q_user == username:
                db.execute(
                    "INSERT INTO questions (student_id, body, created_at, answer, answered_at) VALUES (?,?,?,?,?)",
                    (cur.lastrowid, body, created, answer, answered))
    db.commit()
    print(f"Added {added} sample students ({len(STUDENTS) - added} were already there).")


def remove(db):
    names = [s[1] for s in STUDENTS]
    rows = db.execute(
        f"SELECT student_id FROM users WHERE role='student' AND username IN ({','.join('?' * len(names))})",
        names).fetchall()
    for (sid,) in rows:
        db.execute("DELETE FROM questions WHERE student_id=?", (sid,))
        db.execute("DELETE FROM users WHERE student_id=?", (sid,))
        db.execute("DELETE FROM students WHERE id=?", (sid,))
    db.commit()
    print(f"Removed {len(rows)} sample students.")


if __name__ == "__main__":
    lms.init_db()
    with sqlite3.connect(lms.DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        remove(conn) if "--remove" in sys.argv else add(conn)
