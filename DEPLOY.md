# Put The AI Odyssey LMS online: step by step

Two parts:

- **Part A**: upload the code to GitHub (your online copy of the code).
- **Part B**: run it on PythonAnywhere (the server that makes it a real website).

Your GitHub repo: https://github.com/rajithamittapalli/The-AI-Odyssey

---

## Part A: GitHub

The folder is already a Git repository, and the first commit (a saved snapshot of the code) is made.
The `.gitignore` file keeps your database and secret key **off** GitHub, so student data stays private.

### A1. Upload (push) the code

Open PowerShell in the `AI LMS` folder and run:

```powershell
git push -u origin main
```

The first time, a GitHub sign-in window opens. Choose **Sign in with your browser** and approve.
Then refresh https://github.com/rajithamittapalli/The-AI-Odyssey and you will see your files.

### A2. Every time you change the code later

```powershell
git add .
git commit -m "Describe what you changed"
git push
```

`add` picks the changed files, `commit` saves a snapshot with a message, and `push` uploads it.

---

## Part B: PythonAnywhere

### B1. Create a free account

1. Go to https://www.pythonanywhere.com and click **Pricing & signup**, then **Create a Beginner account** (free).
2. Your username becomes your website address: `https://YOUR-USERNAME.pythonanywhere.com`

### B2. Copy the code from GitHub

1. On the PythonAnywhere **Dashboard**, under **New console**, click **$ Bash**.
2. Type these commands one at a time and press Enter after each:

```bash
git clone https://github.com/rajithamittapalli/The-AI-Odyssey.git
cd The-AI-Odyssey
pip3.13 install --user -r requirements.txt
```

If `pip3.13` is not found, use the newest version that works, such as `pip3.12`, and pick **that same version** in step B3.

### B3. Create the web app

1. Open the **Web** tab at the top and click **Add a new web app**, then **Next**.
2. Choose **Manual configuration** (not "Flask").
3. Choose **Python 3.13** (or the same version you used in B2), then **Next**.

### B4. Point it at your code

Still on the **Web** tab, in the **Code** section:

- **Source code**: `/home/YOUR-USERNAME/The-AI-Odyssey`
- **Working directory**: `/home/YOUR-USERNAME/The-AI-Odyssey`

### B5. Edit the WSGI file (the file that starts your app)

1. In the **Code** section, click the link next to **WSGI configuration file**.
2. Delete **everything** in it.
3. Paste the content of `pythonanywhere_wsgi.py` from this project.
4. Replace `YOUR-USERNAME` with your PythonAnywhere username.
5. Replace `CHOOSE-A-SECRET-SETUP-CODE` with a secret code only you know.
6. Click **Save**.

### B6. Static files (makes the design load faster)

In the **Static files** section, add:

- URL: `/static/`
- Directory: `/home/YOUR-USERNAME/The-AI-Odyssey/static`

Also switch **Force HTTPS** on in the **Security** section.

### B7. Start it

1. Click the green **Reload** button at the top of the **Web** tab.
2. Open `https://YOUR-USERNAME.pythonanywhere.com`
3. You will see the **First-time setup** page. Enter your secret setup code and create your teacher account.

Your online site has its **own empty database**. It does not copy the students from your PC.

### B8. (Optional) Add the sample data online

In a PythonAnywhere **Bash** console:

```bash
cd ~/The-AI-Odyssey
python3.13 seed_sample_data.py
```

Remove it before real students join: `python3.13 seed_sample_data.py --remove`

### B9. Updating the site after you change the code

1. On your PC: `git add .`, `git commit -m "..."`, `git push` (see A2).
2. On PythonAnywhere, in a **Bash** console:

```bash
cd ~/The-AI-Odyssey
git pull
```

3. On the **Web** tab, click **Reload**.

---

## Good to know

- **Free accounts:** PythonAnywhere asks you to log in and click **Run until 3 months from today** on the **Web** tab every 3 months, or the site is switched off.
- **If something breaks:** on the **Web** tab, open the **Error log** link. The last lines say what went wrong.
- **Backups:** your online data is in `/home/YOUR-USERNAME/The-AI-Odyssey/instance/lms.db`. Download it from the **Files** tab now and then.
