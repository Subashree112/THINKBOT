# ThinkBot

**Learn. Practise. Debug. Improve.**

ThinkBot is a free student learning and placement-preparation platform. It has aptitude lessons and quizzes, a programming academy (Python, Java, C, C++), a debugging lab, a built-in tutor, timed mock tests and a progress dashboard. Every student has a private account and private progress.

Everything is free and open source. **No paid API key is needed.**

| Part | Technology |
|---|---|
| Website (frontend) | React, TypeScript, Vite, React Router, Axios, Lucide icons |
| Server (backend) | Python, FastAPI, Pydantic, SQLAlchemy |
| Database | SQLite (a single file, created automatically; the design can move to PostgreSQL later) |

---

## 1. What you need to install (once)

### Python 3.11 or 3.12
1. Go to <https://www.python.org/downloads/> and download Python 3.12.
2. Run the installer. **Tick "Add python.exe to PATH"** on the first screen, then click *Install Now*.
3. Check it: open **Command Prompt** (press the Windows key, type `cmd`, press Enter) and type `python --version`. You should see `Python 3.12.x`.

### Node.js (LTS version)
1. Go to <https://nodejs.org/> and download the **LTS** installer.
2. Run it with the default options.
3. Open a **new** Command Prompt and type `node --version`. You should see a version number such as `v22.x.x`.

### Visual Studio Code (optional but recommended)
Download from <https://code.visualstudio.com/>. Use *File > Open Folder* and open the `ThinkBot` folder. You can open a terminal inside it with *Terminal > New Terminal*.

---

## 2. Easiest way to run ThinkBot (two double-clicks)

1. Unzip `ThinkBot_Complete_Project.zip` somewhere simple, for example `C:\ThinkBot`.
2. Double-click **`start_backend.bat`**. The first time it creates a virtual environment and installs the packages (a few minutes). A black window stays open. **Leave it open.**
3. Double-click **`start_frontend.bat`**. The first time it installs the website packages (a few minutes). Your browser opens automatically. **Leave this window open too.**
4. Use ThinkBot at **<http://localhost:5173>**. Click *Sign up free* to create your account.

To stop ThinkBot, click each black window and press `Ctrl + C`, then close it.

| What | Address |
|---|---|
| Website | <http://localhost:5173> |
| Backend API | <http://127.0.0.1:8000> |
| API documentation | <http://127.0.0.1:8000/docs> |

---

## 3. Running it manually (if you prefer the terminal)

You need **two terminals**, one for the backend and one for the frontend.

### Terminal 1: backend
In VS Code choose *Terminal > New Terminal* (or open Command Prompt) and run these commands one at a time:

```bat
cd C:\ThinkBot\backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

* `cd ...\backend` goes into the backend folder (change the path to where you unzipped the project).
* `python -m venv venv` creates a private Python environment (first time only).
* `venv\Scripts\activate` turns it on. You will see `(venv)` at the start of the line. (In PowerShell, if this is blocked, run `Set-ExecutionPolicy -Scope Process RemoteSigned` first.)
* `pip install -r requirements.txt` installs the packages (first time only).
* The last command starts the server. The database file `backend\thinkbot.db` and all the learning content are created automatically on the first start.

When it works you will see `Uvicorn running on http://127.0.0.1:8000`. Leave it running.

### Terminal 2: frontend
Open a **second** terminal and run:

```bat
cd C:\ThinkBot\frontend
npm install
npm run dev
```

`npm install` is needed the first time only. Then open <http://localhost:5173>.

### macOS / Linux
Same steps, but activate the environment with `source venv/bin/activate` and use `python3` instead of `python`.

---

## 4. Using ThinkBot

* **Dashboard**: your totals, accuracy, daily goals, recommendations and recent activity. A new account shows a friendly "get started" panel instead of empty numbers.
* **Aptitude Academy**: 26 topics in three categories. Read the notes and solved examples, then take a quiz. Answers and explanations appear only after you submit.
* **Programming Academy**: 10 lessons for each of Python, Java, C and C++ (40 in total). Each lesson has a concept, an example with its output, a code explanation, common mistakes, a practice task and a check question. A lesson is marked complete when you answer its check question correctly.
* **Debugging Lab**: 20 exercises (5 per language). Pick the kind of error, edit the code, submit. The solution unlocks after your first attempt.
* **ThinkBot Tutor**: ask about an aptitude topic, a programming idea or an error message, or ask for a simple calculation such as `15% of 240`.
* **Mock Tests**: random questions from four sections, a countdown timer, a question palette, a submit confirmation and a full review with explanations.
* **Progress**: accuracy by section, topic-wise results (weakest first), lesson completion, debugging score and mock-test history.

---

## 5. Running the tests

Backend (from the `backend` folder with the environment active), or just double-click `run_tests.bat` after the first start:

```bat
python -m pytest -q
```

Frontend checks (from the `frontend` folder):

```bat
npm run build            :: type-checks (TypeScript) and builds the production site
npm run check:colours    :: fails if any colour outside the three brand colours is used
```

The content tests compile and run every lesson example and every debugging exercise to prove that the stated output is right. They need `gcc`, `g++` and Java (`javac`) to be installed; if a compiler is missing, those particular tests are skipped (not failed) and the rest still run.

---

## 6. Project structure

```
ThinkBot/
├── backend/
│   ├── app/
│   │   ├── main.py            API entry point
│   │   ├── config.py          settings (reads .env)
│   │   ├── database.py        SQLite connection and start-up
│   │   ├── security.py        password hashing, login tokens
│   │   ├── errors.py          one consistent response format
│   │   ├── models/            database tables
│   │   ├── schemas/           Pydantic request validation
│   │   ├── routes/            API endpoints (auth, aptitude, lessons, debug, tutor, mock tests, progress)
│   │   ├── services/          business logic (analytics, debug checking, tutor, content loading)
│   │   └── content/           ALL learning content (questions, lessons, exercises, tutor knowledge)
│   ├── tests/                 automated tests
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/  pages/  layouts/  services/  hooks/  context/  styles/
│   │   └── App.tsx
│   ├── scripts/check-colours.mjs
│   ├── package.json  vite.config.ts
├── start_backend.bat   start_frontend.bat   run_tests.bat
├── README.md   .gitignore
```

### Database tables
`users`, `auth_sessions`, `questions`, `quiz_attempts`, `quiz_responses`, `lessons`, `lesson_progress`, `debug_exercises`, `debug_attempts`, `mock_tests`, `mock_test_answers`, `mock_test_results`, `tutor_interactions`. Every private table has a `user_id` foreign key, and every private query filters by the logged-in user.

### API responses
Every endpoint answers in the same shape: `{"success": true, "data": ...}` or `{"success": false, "error": {"code": "...", "message": "..."}}`. Browse them all at <http://127.0.0.1:8000/docs>.

---

## 7. Adding more content (no coding skills beyond copy and paste)

All learning content lives in `backend/app/content/`. After editing, restart the backend; new content is loaded automatically and student progress is kept.

| To add | Edit this file |
|---|---|
| More aptitude questions | `aptitude_questions.py` (copy an existing tuple into the topic's list) |
| A new aptitude topic | `aptitude_topics.py` plus questions in `aptitude_questions.py` |
| More programming MCQs for mock tests | `programming_questions.py` |
| A lesson | `lessons_python.py`, `lessons_java.py`, `lessons_c.py`, `lessons_cpp.py` |
| A debugging exercise | `debug_exercises.py` |
| Tutor knowledge | `tutor_kb.py` |

After adding code samples, run `python -m pytest -q` again: it checks that each lesson's stated output is exactly what the code prints and that each debugging exercise's fixed code is accepted while the buggy code is rejected.

---

## 8. Settings (optional)

Copy `backend/.env.example` to `backend/.env` to change settings such as the database location or how many days a login lasts. The defaults work without any file. The frontend's `.env.example` is only needed if the backend runs somewhere other than port 8000.

---

## 9. Security notes

* Passwords are hashed with PBKDF2-HMAC-SHA256 (260,000 rounds, random salt) and never stored in plain text.
* Login tokens are random, stored only as a SHA-256 hash, expire after 7 days and are deleted on logout.
* Repeated failed logins for one email are temporarily blocked (kept in memory; resets when the server restarts).
* Wrong email and wrong password give the same message so accounts cannot be guessed.
* Every private record is filtered by the logged-in user. Another student's mock test looks like "not found".
* Quiz and mock-test answers are never sent to the browser before submission.
* **The Debugging Lab never runs student code.** Submissions are checked as plain text against the expected fix using regular-expression rules, so there is nothing to escape from.
* The login token is kept in the browser's local storage so you stay signed in. This is simple and fine for a learning project; for a public deployment consider cookies with the `HttpOnly` flag, HTTPS and rate limiting at the proxy.
* No API keys exist in the frontend. A future AI key would live only in `backend/.env`.

---

## 10. Known limitations (honest list)

* **Debugging Lab checks text, not behaviour.** A correct fix written in a very different style from the expected one may be rejected, and the hint is there to guide you towards the expected style. Real code execution needs an isolated sandbox (containers with CPU, memory, time and network limits) and is intentionally left for a later version.
* **The tutor is rule-based**, not an AI model. It matches keywords against hand-written content, says so in the interface, and can miss unusual questions. It cannot read or run your program. The code is organised so an AI model can be plugged in later behind the `TutorEngine` interface in `services/tutor_service.py`.
* **Question bank size**: 104 aptitude questions (4 per topic) and 20 programming questions to start. It is designed to grow by adding to the content files.
* **Programming lesson practice tasks** are done in your own editor; the platform checks understanding through the check question, not by running your solution.
* **SQLite** is perfect for one machine or a class; use PostgreSQL for many simultaneous users (change `DATABASE_URL`; the table design is portable).
* The login lockout counter and the mock-test resume data are simple (memory and browser storage) and not meant for large public deployments.
* Daily goals use UTC dates, so the day boundary may differ slightly from your local midnight.
* Brand colours: the interface uses only olive gold `#B8AB38`, deep burgundy `#550003` and soft sand `#E0D794`. White and black appear only as neutral mixing tints to make lighter and darker shades of these three colours (and white as the input-field background). Correct and incorrect answers are marked with icons, labels and border styles, not green or red.

---

## 11. Troubleshooting

| Problem | Fix |
|---|---|
| `'python' is not recognized` | Reinstall Python and tick **Add python.exe to PATH**, then open a new terminal. Or try `py -3` instead of `python`. |
| `'node' is not recognized` | Install Node.js LTS, then open a **new** terminal. |
| The website says "Cannot reach the ThinkBot server" | The backend is not running. Start `start_backend.bat` and check that <http://127.0.0.1:8000/api/health> shows `"status": "ok"`. |
| `Address already in use` / port 8000 or 5173 busy | Close the other program or old ThinkBot window using it. For the backend you can use another port, for example `--port 8001`, and then start the frontend with `set VITE_BACKEND_URL=http://127.0.0.1:8001` before `npm run dev`. |
| `pip install` fails | Check your internet connection. Make sure the environment is activated (you see `(venv)`). |
| PowerShell says scripts are disabled | Run `Set-ExecutionPolicy -Scope Process RemoteSigned`, or use Command Prompt instead. |
| Blank white page | Press `F12`, open the *Console* tab and check for red errors; make sure `npm install` finished without errors. |
| "Too many failed logins" | Wait 5 minutes or restart the backend. |
| I want to start fresh | Stop the backend and delete `backend\thinkbot.db`. A new empty database is created on the next start. |
| Tests say some tests were skipped | Compilers (gcc, g++, Java) are not installed. That is fine for using ThinkBot. |

---

## 12. Planned extensions

The foundation is ready for more languages, more questions, company-specific preparation, difficulty levels (the `difficulty` column already exists), leaderboards, streaks, admin and teacher dashboards, an AI-powered tutor, secure code execution, certificates and a mobile app.
"# THINKBOT" 
