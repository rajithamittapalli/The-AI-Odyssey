"""
AI Odyssey · Learning Portal (LMS)
A small learning-management (LMS) dashboard for the AI Odyssey class.

Teacher: add / edit students, track classes finished, write notes, answer questions.
Student: sign in, see their own record and progress, ask the teacher questions.

Run:  python app.py      then open http://127.0.0.1:5050
"""
import math
import os
import secrets
import sqlite3
from datetime import date, datetime
from functools import wraps

from flask import (Flask, abort, flash, g, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

import course as course_content

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
DB_PATH = os.environ.get("LMS_DB") or os.path.join(INSTANCE_DIR, "lms.db")
DEFAULT_TOTAL_CLASSES = 8  # the 8 modules of The AI Odyssey

os.makedirs(INSTANCE_DIR, exist_ok=True)


def _secret_key():
    """Keep one random secret per install so sessions survive restarts."""
    path = os.path.join(INSTANCE_DIR, "secret_key")
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(secrets.token_hex(32))
    with open(path, encoding="utf-8") as fh:
        return fh.read().strip()


app = Flask(__name__)
app.config.update(
    SECRET_KEY=_secret_key(),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    phone         TEXT NOT NULL DEFAULT '',
    joined_on     TEXT NOT NULL,
    total_classes INTEGER NOT NULL DEFAULT 8,
    classes_done  INTEGER NOT NULL DEFAULT 0,
    notes         TEXT NOT NULL DEFAULT '',
    created_at    TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('teacher', 'student')),
    student_id    INTEGER REFERENCES students(id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS questions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id  INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    body        TEXT NOT NULL,
    created_at  TEXT NOT NULL,
    answer      TEXT,
    answered_at TEXT
);
"""


# ---------------------------------------------------------------- database
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    with sqlite3.connect(DB_PATH) as db:
        db.executescript(SCHEMA)


def now_iso():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def teacher_exists():
    return get_db().execute("SELECT 1 FROM users WHERE role='teacher'").fetchone() is not None


# ---------------------------------------------------------------- security helpers
def csrf_token():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_urlsafe(32)
    return session["_csrf"]


app.jinja_env.globals["csrf_token"] = csrf_token


@app.before_request
def protect_forms():
    if request.method == "POST":
        sent = request.form.get("csrf_token", "")
        if not sent or not secrets.compare_digest(sent, session.get("_csrf", "")):
            abort(400, "Your form expired. Go back, refresh the page and try again.")


def current_user():
    uid = session.get("uid")
    if uid is None:
        return None
    return get_db().execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()


def login_required(role=None):
    def deco(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = current_user()
            if user is None:
                return redirect(url_for("login", next=request.path))
            if role and user["role"] != role:
                abort(403)
            g.user = user
            return view(*args, **kwargs)
        return wrapped
    return deco


def _build_globe():
    """Points for the CSS 3D neural globe on the sign-in page."""
    nodes, n, radius = [], 44, 130
    for k in range(n):
        y = 1 - 2 * (k + 0.5) / n
        lat = math.degrees(math.asin(y))
        lon = (k * 137.508) % 360
        nodes.append({"d": 10 if k % 6 == 0 else 6,
                      "c": "#A98BFF" if k % 3 == 0 else "#5CE1F2",
                      "t": f"rotateY({lon:.1f}deg) rotateX({lat:.1f}deg) translateZ({radius}px)"})
    rings = [f"rotateY({a}deg)" for a in range(0, 180, 30)] + ["rotateX(90deg)"]
    return {"nodes": nodes, "rings": rings}


GLOBE = _build_globe()


@app.context_processor
def inject_user():
    me = current_user()
    open_count = 0
    if me is not None and me["role"] == "teacher":
        open_count = get_db().execute("SELECT COUNT(*) FROM questions WHERE answer IS NULL").fetchone()[0]
    return {"me": me, "today": date.today().isoformat(), "globe": GLOBE, "open_count": open_count}


# ---------------------------------------------------------------- small utils
def progress(row):
    total = max(int(row["total_classes"]), 1)
    done = min(max(int(row["classes_done"]), 0), total)
    return {"done": done, "total": total, "left": total - done,
            "pct": round(done * 100 / total)}


def pretty_date(iso):
    try:
        return datetime.strptime(iso[:10], "%Y-%m-%d").strftime("%d %b %Y")
    except (TypeError, ValueError):
        return iso or ""


app.jinja_env.filters["pretty_date"] = pretty_date


def read_student_form(form, require_password):
    """Validate the add / edit student form. Returns (data, errors)."""
    errors = []
    data = {
        "name": form.get("name", "").strip(),
        "phone": form.get("phone", "").strip(),
        "joined_on": form.get("joined_on", "").strip(),
        "notes": form.get("notes", "").strip(),
        "username": form.get("username", "").strip(),
        "password": form.get("password", ""),
    }
    if not data["name"]:
        errors.append("Please enter the student's name.")
    if data["phone"] and not all(c.isdigit() or c in "+-() " for c in data["phone"]):
        errors.append("Phone number can only contain digits, spaces and + - ( ).")
    try:
        datetime.strptime(data["joined_on"], "%Y-%m-%d")
    except ValueError:
        errors.append("Please choose the date the student joined.")
    try:
        data["total_classes"] = int(form.get("total_classes", DEFAULT_TOTAL_CLASSES))
        data["classes_done"] = int(form.get("classes_done", 0))
        if data["total_classes"] < 1:
            errors.append("Total classes must be at least 1.")
        if not 0 <= data["classes_done"] <= data["total_classes"]:
            errors.append("Classes finished must be between 0 and the total number of classes.")
    except ValueError:
        errors.append("Classes must be whole numbers.")
    if not data["username"]:
        errors.append("Please choose a login username for the student.")
    if require_password and len(data["password"]) < 6:
        errors.append("The student's password must be at least 6 characters.")
    if not require_password and data["password"] and len(data["password"]) < 6:
        errors.append("A new password must be at least 6 characters.")
    return data, errors


# ---------------------------------------------------------------- auth routes
@app.route("/")
def home():
    user = current_user()
    if not teacher_exists():
        return redirect(url_for("setup"))
    if user is None:
        return redirect(url_for("course"))
    return redirect(url_for("teacher_dashboard" if user["role"] == "teacher" else "my_dashboard"))


@app.route("/course")
def course():
    """The public course website: 8 lessons with quizzes. No sign-in needed."""
    return render_template("course.html", modules=course_content.MODULES,
                           question_count=course_content.QUESTION_COUNT,
                           stars=course_content.STARS, nodes=course_content.NODES,
                           rings=course_content.RINGS)


@app.route("/setup", methods=["GET", "POST"])
def setup():
    """First run only: create the teacher's account."""
    if teacher_exists():
        return redirect(url_for("login"))
    error = None
    # On a public server, set LMS_SETUP_CODE (in the WSGI file) so only you can create the teacher account.
    setup_code = os.environ.get("LMS_SETUP_CODE", "")
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")
        if setup_code and not secrets.compare_digest(request.form.get("setup_code", ""), setup_code):
            error = "The setup code is not correct."
        elif not username:
            error = "Please choose a username."
        elif len(password) < 6:
            error = "Password must be at least 6 characters."
        elif password != confirm:
            error = "The two passwords do not match."
        else:
            db = get_db()
            db.execute("INSERT INTO users (username, password_hash, role) VALUES (?,?, 'teacher')",
                       (username, generate_password_hash(password)))
            db.commit()
            flash("Teacher account created. Please sign in.", "ok")
            return redirect(url_for("login"))
    return render_template("setup.html", error=error, need_code=bool(setup_code))


@app.route("/login", methods=["GET", "POST"])
def login():
    if not teacher_exists():
        return redirect(url_for("setup"))
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = get_db().execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            token = session.get("_csrf")
            session.clear()
            session["uid"] = user["id"]
            if token:
                session["_csrf"] = token
            nxt = request.args.get("next", "")
            if nxt.startswith("/") and not nxt.startswith("//"):
                return redirect(nxt)
            return redirect(url_for("home"))
        error = "Wrong username or password."
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have signed out.", "ok")
    return redirect(url_for("login"))


# ---------------------------------------------------------------- teacher
@app.route("/teacher")
@login_required("teacher")
def teacher_dashboard():
    db = get_db()
    q = request.args.get("q", "").strip()
    sql = """SELECT s.*, u.username,
                    (SELECT COUNT(*) FROM questions WHERE student_id=s.id AND answer IS NULL) AS open_q
             FROM students s LEFT JOIN users u ON u.student_id = s.id"""
    params = ()
    if q:
        sql += " WHERE s.name LIKE ? OR s.phone LIKE ? OR u.username LIKE ?"
        params = (f"%{q}%",) * 3
    sql += " ORDER BY s.name COLLATE NOCASE"
    rows = db.execute(sql, params).fetchall()
    students = [dict(r, **progress(r)) for r in rows]

    all_rows = db.execute("SELECT total_classes, classes_done FROM students").fetchall()
    total_students = len(all_rows)
    finished = sum(1 for r in all_rows if progress(r)["left"] == 0)
    avg = round(sum(progress(r)["pct"] for r in all_rows) / total_students) if total_students else 0
    open_questions = db.execute("SELECT COUNT(*) FROM questions WHERE answer IS NULL").fetchone()[0]
    return render_template("teacher_dashboard.html", students=students, q=q,
                           stats={"students": total_students, "finished": finished,
                                  "avg": avg, "open": open_questions})


@app.route("/teacher/students/new", methods=["GET", "POST"])
@login_required("teacher")
def student_new():
    errors, data = [], {"joined_on": date.today().isoformat(),
                        "total_classes": DEFAULT_TOTAL_CLASSES, "classes_done": 0}
    if request.method == "POST":
        data, errors = read_student_form(request.form, require_password=True)
        db = get_db()
        if not errors and db.execute("SELECT 1 FROM users WHERE username=?", (data["username"],)).fetchone():
            errors.append("That username is already taken. Please choose another.")
        if not errors:
            cur = db.execute(
                """INSERT INTO students (name, phone, joined_on, total_classes, classes_done, notes, created_at)
                   VALUES (?,?,?,?,?,?,?)""",
                (data["name"], data["phone"], data["joined_on"], data["total_classes"],
                 data["classes_done"], data["notes"], now_iso()))
            db.execute("INSERT INTO users (username, password_hash, role, student_id) VALUES (?,?, 'student', ?)",
                       (data["username"], generate_password_hash(data["password"]), cur.lastrowid))
            db.commit()
            flash(f"{data['name']} was added. Share their username and password with them.", "ok")
            return redirect(url_for("teacher_dashboard"))
    return render_template("student_form.html", data=data, errors=errors, editing=False)


def _student_or_404(sid):
    row = get_db().execute(
        """SELECT s.*, u.username FROM students s LEFT JOIN users u ON u.student_id = s.id
           WHERE s.id=?""", (sid,)).fetchone()
    if row is None:
        abort(404)
    return row


@app.route("/teacher/students/<int:sid>")
@login_required("teacher")
def student_detail(sid):
    st = _student_or_404(sid)
    questions = get_db().execute(
        "SELECT * FROM questions WHERE student_id=? ORDER BY id DESC", (sid,)).fetchall()
    return render_template("student_detail.html", s=dict(st, **progress(st)), questions=questions)


@app.route("/teacher/students/<int:sid>/edit", methods=["GET", "POST"])
@login_required("teacher")
def student_edit(sid):
    st = _student_or_404(sid)
    data, errors = dict(st), []
    if request.method == "POST":
        data, errors = read_student_form(request.form, require_password=False)
        db = get_db()
        clash = db.execute("SELECT 1 FROM users WHERE username=? AND (student_id IS NULL OR student_id<>?)",
                           (data["username"], sid)).fetchone()
        if not errors and clash:
            errors.append("That username is already taken. Please choose another.")
        if not errors:
            db.execute(
                """UPDATE students SET name=?, phone=?, joined_on=?, total_classes=?, classes_done=?, notes=?
                   WHERE id=?""",
                (data["name"], data["phone"], data["joined_on"], data["total_classes"],
                 data["classes_done"], data["notes"], sid))
            db.execute("UPDATE users SET username=? WHERE student_id=?", (data["username"], sid))
            if data["password"]:
                db.execute("UPDATE users SET password_hash=? WHERE student_id=?",
                           (generate_password_hash(data["password"]), sid))
            db.commit()
            flash("Student details saved.", "ok")
            return redirect(url_for("student_detail", sid=sid))
    return render_template("student_form.html", data=data, errors=errors, editing=True, sid=sid)


@app.route("/teacher/students/<int:sid>/class", methods=["POST"])
@login_required("teacher")
def student_class_step(sid):
    """+1 / -1 finished class, straight from the dashboard."""
    st = _student_or_404(sid)
    step = 1 if request.form.get("step") == "up" else -1
    done = min(max(st["classes_done"] + step, 0), st["total_classes"])
    db = get_db()
    db.execute("UPDATE students SET classes_done=? WHERE id=?", (done, sid))
    db.commit()
    back = request.form.get("back", "")
    return redirect(back if back.startswith("/") and not back.startswith("//") else url_for("teacher_dashboard"))


@app.route("/teacher/students/<int:sid>/delete", methods=["POST"])
@login_required("teacher")
def student_delete(sid):
    st = _student_or_404(sid)
    db = get_db()
    db.execute("DELETE FROM questions WHERE student_id=?", (sid,))
    db.execute("DELETE FROM users WHERE student_id=?", (sid,))
    db.execute("DELETE FROM students WHERE id=?", (sid,))
    db.commit()
    flash(f"{st['name']} was removed.", "ok")
    return redirect(url_for("teacher_dashboard"))


@app.route("/teacher/questions")
@login_required("teacher")
def teacher_questions():
    show = request.args.get("show", "open")
    where = "q.answer IS NULL" if show == "open" else "q.answer IS NOT NULL"
    rows = get_db().execute(
        f"""SELECT q.*, s.name AS student_name FROM questions q JOIN students s ON s.id = q.student_id
            WHERE {where} ORDER BY q.id DESC""").fetchall()
    return render_template("teacher_questions.html", questions=rows, show=show)


@app.route("/teacher/questions/<int:qid>/answer", methods=["POST"])
@login_required("teacher")
def answer_question(qid):
    answer = request.form.get("answer", "").strip()
    if not answer:
        flash("Please write an answer before sending.", "err")
    else:
        db = get_db()
        db.execute("UPDATE questions SET answer=?, answered_at=? WHERE id=?", (answer, now_iso(), qid))
        db.commit()
        flash("Answer sent to the student.", "ok")
    back = request.form.get("back", "")
    return redirect(back if back.startswith("/") and not back.startswith("//") else url_for("teacher_questions"))


# ---------------------------------------------------------------- student
@app.route("/me", methods=["GET", "POST"])
@login_required("student")
def my_dashboard():
    sid = g.user["student_id"]
    db = get_db()
    if request.method == "POST":
        body = request.form.get("question", "").strip()
        if not body:
            flash("Please type your question first.", "err")
        elif len(body) > 2000:
            flash("Please keep your question under 2000 characters.", "err")
        else:
            db.execute("INSERT INTO questions (student_id, body, created_at) VALUES (?,?,?)",
                       (sid, body, now_iso()))
            db.commit()
            flash("Your question was sent to your teacher.", "ok")
        return redirect(url_for("my_dashboard") + "#ask")
    st = _student_or_404(sid)
    questions = db.execute("SELECT * FROM questions WHERE student_id=? ORDER BY id DESC", (sid,)).fetchall()
    return render_template("my_dashboard.html", s=dict(st, **progress(st)), questions=questions)


@app.errorhandler(403)
def forbidden(_e):
    return render_template("message.html", title="Not allowed",
                           text="This page is not available for your account."), 403


@app.errorhandler(404)
def not_found(_e):
    return render_template("message.html", title="Page not found",
                           text="We couldn't find that page."), 404


@app.errorhandler(400)
def bad_request(e):
    return render_template("message.html", title="Please try again", text=e.description), 400


init_db()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5050"))
    print(f"\n  AI Odyssey · Learning Portal (LMS) is running at http://127.0.0.1:{port}\n")
    app.run(host="127.0.0.1", port=port, debug=False)
