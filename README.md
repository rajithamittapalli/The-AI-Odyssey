# The AI Odyssey · Learning Portal (LMS)

A Python (Flask) dashboard for the students of the AI Odyssey class.

**Course website** (the front page, open to everyone)
- 8 lessons on how AI began, how it works and what comes next, each with a 3-question quiz
- Quiz scores are remembered in the visitor's own browser; they are not sent to the teacher
- Lesson text: `templates/_course_lessons.html`. Module titles and quizzes: `course.py`

**Teacher**
- Add, edit and remove students: name, phone number, date joined, notes
- Track classes finished; "left to finish" is calculated automatically (default course: 8 classes)
- +1 / −1 class buttons right on the dashboard
- See and answer every student's questions

**Student**
- Sign in to see their own details, progress, and the teacher's notes
- Ask the teacher questions and read the answers

## Run it

```powershell
python -m pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5050

The first visit asks you to create the teacher account. Then sign in and add your students:
you choose each student's username and password and share them privately.

All data is saved in `instance/lms.db` (SQLite). Back up that file to keep your records.
That folder is never uploaded to GitHub (see `.gitignore`).

## Sample data

`python seed_sample_data.py` adds 8 sample students and questions; `python seed_sample_data.py --remove` takes them out.

## Put it online

See [DEPLOY.md](DEPLOY.md) for GitHub and PythonAnywhere, step by step.
