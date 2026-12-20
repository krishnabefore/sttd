# CogniPath

Study with a plan. Practise with feedback.

**Live site:** https://sttd.vercel.app

A study platform with three parts that work together:

- **Learn** - short theory articles with code in Python, C++, Java and JavaScript.
- **Practice** - coding problems with a built-in editor, a judge (examples, hidden tests, verdicts), hints, an editorial and a rule-based **Tutor** that answers wrong submissions with questions, not solutions.
- **Plan** - a short wizard builds a day-by-day **roadmap** for a goal (interview, exam or interest), re-plans when you fall behind, and a **dashboard** shows streak, weak topics and recent attempts.

The older course planner (subjects, ranked courses, quizzes) still lives at `/`.

> **A note on names.** The product is called CogniPath. Some internal identifiers still use the earlier working name "StudyPath" (environment variables such as `STUDYPATH_SANDBOX`, the `studypath-judge` image, the `studypath.db` file and the `studypath` database). They are left unchanged so that existing setups keep working.

## Run it on your computer (Windows)

1. Install Python (tick "Add Python to PATH") and MySQL Community Server.
2. Double-click `setup.bat` once. It installs the libraries, asks for your MySQL root password (not saved), creates the project's MySQL login and loads the sample data.
3. Double-click `start.bat` any time. The app opens at http://127.0.0.1:5000

To judge C++, Java and JavaScript solutions you also need `g++`, `javac`/`java` and `node` on your PATH. Python needs nothing extra. A language whose tool is missing simply cannot be run.

From PowerShell, inside the project folder (with the virtual environment active):

```
python app.py                              start the app
python seed.py                             load or refresh the problems and courses
python -m unittest discover -s tests       run every test
```

No MySQL? Set `DB_BACKEND=sqlite` and the app keeps everything in one local file, `studypath.db`.

## Pages

| Address                | What it is                                                  |
| ---------------------- | ----------------------------------------------------------- |
| `/`                    | Course planner (wizard, plan, quizzes)                      |
| `/start`               | Roadmap wizard: goal, level, language, deadline, daily time |
| `/path/<id>`           | Your roadmap, day by day, with a streak                     |
| `/path/<id>/dashboard` | Progress, weak topics, last two weeks, recent attempts      |
| `/learn`               | Theory articles by section                                  |
| `/problems`            | Problem list; `/problems/<slug>` opens the workspace        |

Accounts are optional. Without one, a roadmap is reached through its own link, so bookmark it. With one (`/signup`), your roadmaps are private to you and listed at `/account`.

## How it is organised

| File or folder                           | Job                                                                                 |
| ---------------------------------------- | ----------------------------------------------------------------------------------- |
| `app.py`, `recommender.py`               | Course planner routes and ranking                                                   |
| `planner.py`, `roadmap.py`               | Roadmap wizard and the pure planning engine (re-planning, review days)              |
| `progress.py`, `dashboard.py`            | Marking items solved, streaks, dashboard numbers                                    |
| `problems.py`, `judge.py`, `executor.py` | Problem pages and API, verdicts, sandboxed running                                  |
| `tutor.py`                               | Rule-based coaching from a judge result                                             |
| `problems_seed.py`, `problems_batch*.py` | The problem bank (see `PROBLEM_SPEC.md` for the format)                             |
| `theory/`                                | Theory articles, one file each, registered in `theory/__init__.py`                  |
| `practice_links.py`                      | Links course practice questions to problems on this site                            |
| `accounts.py`                            | Sign up, log in, private roadmaps (`python accounts.py claim <username> <path_id>`) |
| `hardening.py`                           | Secret key, same-origin check, security headers, size limit                         |
| `schema.sql`, `db.py`, `seed.py`         | Tables, database helper, seed data                                                  |
| `tests/`                                 | Unit and API tests                                                                  |

## Adding content

- **A problem:** add a dictionary to a `problems_batchN.py` file following `PROBLEM_SPEC.md`, list the module in `problems_seed.py` and in `BATCH_MODULES` in `tests/test_problem_bank.py`, then run `python seed.py`. The tests run your reference solution and check the examples, hints and hidden tests.
- **A theory article:** create `theory/<name>.py` with an `ARTICLE` dictionary (every code block needs all four languages and an input/output pair), add it to `theory/__init__.py`, then run `python -m unittest tests.test_theory`. That test compiles and runs every code block.

## Settings

All optional, set as environment variables.

| Variable                            | Meaning                                                                               |
| ----------------------------------- | ------------------------------------------------------------------------------------- |
| `DB_BACKEND`                        | `mysql` (default) or `sqlite`                                                         |
| `DB_HOST`, `DB_USER`, `DB_PASSWORD` | MySQL connection (defaults: localhost, cognipath, cognipath)                          |
| `SQLITE_PATH`                       | Location of the SQLite file                                                           |
| `STUDYPATH_SECRET_KEY`              | A long random string. Set it on any server                                            |
| `STUDYPATH_ALLOWED_ORIGINS`         | Extra sites allowed to post, e.g. `https://study.example.com`                         |
| `STUDYPATH_DISABLE_RUN`             | `1` switches off running learner code (run, examples, submit)                         |
| `STUDYPATH_DEBUG`                   | `1` turns on Flask debug mode. Never on a server                                      |
| `STUDYPATH_REQUIRE_LOGIN`           | `1` means making a roadmap needs an account, and roadmaps without an owner are closed |
| `STUDYPATH_SECURE_COOKIES`          | `1` marks the login cookie HTTPS-only. Set it behind HTTPS                            |

## Before you put it on the internet

The app is safe enough for your own computer or a classroom network. A public server needs more:

1. **Run learner code in a container.** `executor.py` limits time, memory and output and removes the network where the host allows it, but the code still runs as the same user as the web server. This is not a security boundary. Put the whole app (or a separate judge service) in a locked-down container, or set `STUDYPATH_DISABLE_RUN=1` and publish only the articles and the planner.
2. **Require accounts.** Set `STUDYPATH_REQUIRE_LOGIN=1` so every roadmap belongs to someone. Roadmaps made before accounts can be given an owner with `python accounts.py claim <username> <path_id>`. There is no password reset yet.
3. **Use a real server and HTTPS.** Do not use `python app.py`. For example `pip install waitress` and `waitress-serve --listen=127.0.0.1:8000 app:app` behind a reverse proxy (nginx, Caddy) that handles HTTPS.
4. **Set `STUDYPATH_SECRET_KEY`**, use your own MySQL password instead of the sample one, and leave `STUDYPATH_DEBUG` unset.
5. **Back up the database** regularly, for example `mysqldump studypath > backup.sql`.

## Known limits

- Rate limiting of code runs is per visitor address, per process, and in memory. It resets when the app restarts.
- Ratings, prices and popularity of the sample courses in `seed.py` are sample values; course links are search links.
- The tutor is rule-based. It reacts to verdicts, error messages, your code's shape and the problem's limits. It does not read your intent the way a person would.

### Account tools (change or reset a password)

- Logged in: open `/account` and use "Change password". It logs you out on every other device.
- Forgot the password: there is no email, so reset it from the terminal in the project folder: `python accounts.py passwd <username>` (it asks for the new password twice and hides what you type).
- Delete my account (on `/account`) removes the account and all of its roadmaps, attempts and notes.

## Running code safely on a public server

On your own computer the built-in runner is fine. On the internet it is not: it runs a learner's program as the same user as the web server. For a public server, judge every run inside a locked-down Docker container.

1. Install Docker on the server and let the user that runs CogniPath use it (run the web app as its own user).
2. Build the judge image once, in the project folder: `python sandbox.py build`
3. Set these before starting the app:
   - `STUDYPATH_SANDBOX=docker` (judge in containers)
   - `STUDYPATH_PUBLIC=1` (if the container judge is ever missing, code running switches off instead of running unsafely)
4. Prove it works on THIS machine: `python sandbox.py selftest`. It tries to reach the network, write files, fork-bomb, eat memory and loop forever, and prints PASS or FAIL for each. Do not open the server to the public until it says "The sandbox holds."

Each run uses a fresh container with no network, a read-only filesystem, no Linux capabilities, a normal user, and limits on memory, CPU and processes. Nothing from your project (files, secrets, database settings) is passed in.

| Setting                    | Meaning                                         | Default           |
| -------------------------- | ----------------------------------------------- | ----------------- |
| `STUDYPATH_SANDBOX`        | `local` or `docker`                             | `local`           |
| `STUDYPATH_PUBLIC`         | `1`: code only runs if the docker sandbox is on | off               |
| `STUDYPATH_JUDGE_IMAGE`    | image name                                      | `studypath-judge` |
| `STUDYPATH_DOCKER_BIN`     | container command (`podman` also works)         | `docker`          |
| `STUDYPATH_SANDBOX_MEMORY` | memory for one run                              | `768m`            |
| `STUDYPATH_SANDBOX_CPUS`   | CPUs for one run                                | `1`               |
| `STUDYPATH_SANDBOX_PIDS`   | processes for one run                           | `256`             |
| `MAX_CONCURRENT_RUNS`      | runs at the same time                           | `4`               |

Limits: permission to run docker is close to full control of the machine, so keep that user's other powers small, or use rootless Docker or podman. A determined learner can fake the verdict of their own submission, but not reach anything else. `python sandbox.py status` shows the current settings.
