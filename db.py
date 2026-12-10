"""Database layer: MySQL primary with automatic local SQLite fallback.

Set DB_BACKEND=sqlite to force SQLite, DB_BACKEND=mysql to require MySQL, or leave unset
(auto) to use MySQL when reachable and fall back to a local SQLite file otherwise."""
import os
import re
import sqlite3

import mysql.connector

HERE = os.path.dirname(os.path.abspath(__file__))

DB = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'cognipath'),
    'password': os.getenv('DB_PASSWORD', 'cognipath'),
    'database': os.getenv('DB_NAME', 'studypath'),
}

DEFAULT_SQLITE_PATH = os.path.join(HERE, 'studypath.db')

SQLITE_SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS subjects (
  subject_id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT UNIQUE,
  name TEXT NOT NULL UNIQUE,
  description TEXT NOT NULL DEFAULT '',
  sort_order INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS topics (
  topic_id INTEGER PRIMARY KEY AUTOINCREMENT,
  subject_id INTEGER NOT NULL,
  slug TEXT UNIQUE,
  name TEXT NOT NULL,
  summary TEXT NOT NULL DEFAULT '',
  difficulty TEXT NOT NULL DEFAULT 'Beginner',
  sequence_order INTEGER NOT NULL,
  est_hours INTEGER NOT NULL,
  FOREIGN KEY (subject_id) REFERENCES subjects(subject_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS articles (
  article_id INTEGER PRIMARY KEY AUTOINCREMENT,
  topic_id INTEGER NOT NULL UNIQUE,
  title TEXT NOT NULL,
  reading_minutes INTEGER NOT NULL DEFAULT 8,
  overview TEXT NOT NULL,
  body_markdown TEXT NOT NULL,
  complexity_json TEXT NOT NULL,
  code_examples_json TEXT NOT NULL,
  key_takeaways_json TEXT NOT NULL,
  FOREIGN KEY (topic_id) REFERENCES topics(topic_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS courses (
  course_id INTEGER PRIMARY KEY AUTOINCREMENT,
  topic_id INTEGER NOT NULL,
  title TEXT NOT NULL,
  platform TEXT NOT NULL,
  url TEXT NOT NULL,
  level TEXT NOT NULL,
  rating REAL NOT NULL,
  is_free INTEGER NOT NULL,
  price_label TEXT NOT NULL,
  popularity INTEGER NOT NULL DEFAULT 50,
  FOREIGN KEY (topic_id) REFERENCES topics(topic_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS questions (
  question_id INTEGER PRIMARY KEY AUTOINCREMENT,
  topic_id INTEGER NOT NULL,
  title TEXT NOT NULL,
  difficulty TEXT NOT NULL,
  url TEXT NULL,
  FOREIGN KEY (topic_id) REFERENCES topics(topic_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS quiz_questions (
  quiz_id INTEGER PRIMARY KEY AUTOINCREMENT,
  topic_id INTEGER NOT NULL,
  prompt TEXT NOT NULL,
  option_a TEXT NOT NULL,
  option_b TEXT NOT NULL,
  option_c TEXT NOT NULL,
  option_d TEXT NOT NULL,
  correct_option TEXT NOT NULL,
  explanation TEXT NOT NULL DEFAULT '',
  FOREIGN KEY (topic_id) REFERENCES topics(topic_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS learners (
  learner_id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  education TEXT NOT NULL,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS study_plans (
  plan_id INTEGER PRIMARY KEY AUTOINCREMENT,
  learner_id INTEGER NOT NULL,
  subject_id INTEGER NOT NULL,
  level TEXT NOT NULL,
  goal TEXT,
  budget TEXT NOT NULL,
  hours_per_week INTEGER NOT NULL,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (learner_id) REFERENCES learners(learner_id),
  FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
);

CREATE TABLE IF NOT EXISTS plan_items (
  item_id INTEGER PRIMARY KEY AUTOINCREMENT,
  plan_id INTEGER NOT NULL,
  course_id INTEGER NOT NULL,
  week_no INTEGER NOT NULL,
  done INTEGER NOT NULL DEFAULT 0,
  FOREIGN KEY (plan_id) REFERENCES study_plans(plan_id) ON DELETE CASCADE,
  FOREIGN KEY (course_id) REFERENCES courses(course_id)
);

CREATE TABLE IF NOT EXISTS topic_progress (
  progress_id INTEGER PRIMARY KEY AUTOINCREMENT,
  plan_id INTEGER NOT NULL,
  topic_id INTEGER NOT NULL,
  best_score INTEGER NOT NULL DEFAULT 0,
  passed INTEGER NOT NULL DEFAULT 0,
  completed_at TEXT NULL,
  UNIQUE (plan_id, topic_id),
  FOREIGN KEY (plan_id) REFERENCES study_plans(plan_id) ON DELETE CASCADE,
  FOREIGN KEY (topic_id) REFERENCES topics(topic_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS problems (
  problem_id INTEGER PRIMARY KEY AUTOINCREMENT,
  topic_id INTEGER NULL,
  slug TEXT NOT NULL UNIQUE,
  title TEXT NOT NULL,
  difficulty TEXT NOT NULL,
  pattern TEXT NOT NULL,
  est_minutes INTEGER NOT NULL,
  levels TEXT NOT NULL,
  companies TEXT NOT NULL DEFAULT '',
  statement TEXT NOT NULL,
  input_format TEXT NOT NULL,
  output_format TEXT NOT NULL,
  constraints_text TEXT NOT NULL,
  examples_json TEXT NOT NULL,
  hints_json TEXT NOT NULL,
  discussion_json TEXT NOT NULL,
  editorial TEXT NOT NULL,
  solution_code TEXT NOT NULL,
  time_limit_ms INTEGER NOT NULL DEFAULT 2000,
  memory_limit_mb INTEGER NOT NULL DEFAULT 256,
  FOREIGN KEY (topic_id) REFERENCES topics(topic_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS problem_tracks (
  placement_id INTEGER PRIMARY KEY AUTOINCREMENT,
  problem_id INTEGER NOT NULL,
  track TEXT NOT NULL,
  unit_no INTEGER NOT NULL,
  unit_name TEXT NOT NULL,
  priority INTEGER NOT NULL,
  seq INTEGER NOT NULL,
  UNIQUE (problem_id, track),
  FOREIGN KEY (problem_id) REFERENCES problems(problem_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS test_cases (
  test_id INTEGER PRIMARY KEY AUTOINCREMENT,
  problem_id INTEGER NOT NULL,
  ordinal INTEGER NOT NULL,
  is_public INTEGER NOT NULL,
  input_text TEXT NOT NULL,
  expected_text TEXT NOT NULL,
  FOREIGN KEY (problem_id) REFERENCES problems(problem_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS paths (
  path_id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  role TEXT NOT NULL,
  level TEXT NOT NULL,
  goal TEXT NOT NULL,
  track TEXT NOT NULL,
  subject_id INTEGER NULL,
  language TEXT NOT NULL,
  deadline_days INTEGER NOT NULL,
  minutes_per_day INTEGER NOT NULL,
  start_date TEXT NOT NULL,
  last_replan_day INTEGER NOT NULL DEFAULT 0,
  plan_note TEXT NULL,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (subject_id) REFERENCES subjects(subject_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS path_items (
  item_id INTEGER PRIMARY KEY AUTOINCREMENT,
  path_id INTEGER NOT NULL,
  problem_id INTEGER NOT NULL,
  curriculum_order INTEGER NOT NULL,
  day_no INTEGER NULL,
  status TEXT NOT NULL DEFAULT 'pending',
  hints_used INTEGER NOT NULL DEFAULT 0,
  solved_at TEXT NULL,
  UNIQUE (path_id, problem_id),
  FOREIGN KEY (path_id) REFERENCES paths(path_id) ON DELETE CASCADE,
  FOREIGN KEY (problem_id) REFERENCES problems(problem_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS article_progress (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  path_id INTEGER NOT NULL,
  topic_id INTEGER NOT NULL,
  read_at TEXT NOT NULL,
  UNIQUE (path_id, topic_id),
  FOREIGN KEY (path_id) REFERENCES paths(path_id) ON DELETE CASCADE,
  FOREIGN KEY (topic_id) REFERENCES topics(topic_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS path_topic_progress (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  path_id INTEGER NOT NULL,
  topic_id INTEGER NOT NULL,
  best_score INTEGER NOT NULL DEFAULT 0,
  passed INTEGER NOT NULL DEFAULT 0,
  completed_at TEXT NULL,
  UNIQUE (path_id, topic_id),
  FOREIGN KEY (path_id) REFERENCES paths(path_id) ON DELETE CASCADE,
  FOREIGN KEY (topic_id) REFERENCES topics(topic_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS submissions (
  submission_id INTEGER PRIMARY KEY AUTOINCREMENT,
  path_id INTEGER NOT NULL,
  problem_id INTEGER NOT NULL,
  language TEXT NOT NULL,
  code TEXT NOT NULL,
  verdict TEXT NOT NULL,
  passed INTEGER NOT NULL DEFAULT 0,
  total INTEGER NOT NULL DEFAULT 0,
  runtime_ms INTEGER NULL,
  memory_mb REAL NULL,
  created_at TEXT NOT NULL,
  FOREIGN KEY (path_id) REFERENCES paths(path_id) ON DELETE CASCADE,
  FOREIGN KEY (problem_id) REFERENCES problems(problem_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS problem_notes (
  note_id INTEGER PRIMARY KEY AUTOINCREMENT,
  path_id INTEGER NOT NULL,
  problem_id INTEGER NOT NULL,
  body TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  UNIQUE (path_id, problem_id),
  FOREIGN KEY (path_id) REFERENCES paths(path_id) ON DELETE CASCADE,
  FOREIGN KEY (problem_id) REFERENCES problems(problem_id) ON DELETE CASCADE
);
"""

_DETECTED_BACKEND = None


def sqlite_path():
    return os.getenv('STUDYPATH_SQLITE_PATH', DEFAULT_SQLITE_PATH)


def backend():
    """Return 'mysql' or 'sqlite' based on DB_BACKEND and server reachability."""
    global _DETECTED_BACKEND
    forced = os.getenv('DB_BACKEND', 'auto').lower()
    if forced in ('mysql', 'sqlite'):
        return forced
    if _DETECTED_BACKEND is not None:
        return _DETECTED_BACKEND
    try:
        conn = mysql.connector.connect(connection_timeout=1, **DB)
        conn.close()
        _DETECTED_BACKEND = 'mysql'
    except Exception:
        _DETECTED_BACKEND = 'sqlite'
    return _DETECTED_BACKEND


def reset_backend_cache():
    global _DETECTED_BACKEND
    _DETECTED_BACKEND = None


def _sqlite_connect():
    path = sqlite_path()
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def ensure_sqlite_schema(conn=None):
    close = conn is None
    if conn is None:
        conn = _sqlite_connect()
    try:
        conn.executescript(SQLITE_SCHEMA)
        conn.commit()
    finally:
        if close:
            conn.close()


def _to_sqlite_sql(sql):
    """Replace %s parameter placeholders with ? outside single-quoted literals."""
    parts = re.split(r"('(?:''|[^'])*')", sql)
    for i in range(0, len(parts), 2):
        parts[i] = parts[i].replace('%s', '?')
    return ''.join(parts)


class DictCursorWrapper:
    """Normalizes sqlite3 cursor methods (execute with %s, fetchall -> list[dict]) for seeders."""

    def __init__(self, conn, is_sqlite):
        self._conn = conn
        self._is_sqlite = is_sqlite
        self._cur = conn.cursor() if is_sqlite else conn.cursor(dictionary=True, buffered=True)

    @property
    def lastrowid(self):
        return self._cur.lastrowid

    def execute(self, sql, params=()):
        if self._is_sqlite:
            sql = _to_sqlite_sql(sql)
            params = tuple(int(p) if isinstance(p, bool) else p for p in params)
        return self._cur.execute(sql, params)

    def fetchone(self):
        row = self._cur.fetchone()
        if row is None:
            return None
        return dict(row) if self._is_sqlite else row

    def fetchall(self):
        rows = self._cur.fetchall()
        return [dict(r) for r in rows] if self._is_sqlite else rows


def connect():
    """Return (conn, is_sqlite) for multi-statement transactions (used by seed.py)."""
    if backend() == 'mysql':
        return mysql.connector.connect(**DB), False
    conn = _sqlite_connect()
    ensure_sqlite_schema(conn)
    return conn, True


def query(sql, params=(), one=False, commit=False):
    """Run one SQL statement.
    SELECT -> list of dict rows (or a single dict if one=True)
    INSERT/UPDATE/DELETE (commit=True) -> cur.lastrowid."""
    if backend() == 'mysql':
        conn = mysql.connector.connect(**DB)
        try:
            cur = conn.cursor(dictionary=True, buffered=True)
            cur.execute(sql, params)
            if commit:
                conn.commit()
                return cur.lastrowid
            return cur.fetchone() if one else cur.fetchall()
        finally:
            conn.close()

    conn = _sqlite_connect()
    try:
        ensure_sqlite_schema(conn)
        cur = conn.cursor()
        sqlite_params = tuple(int(p) if isinstance(p, bool) else p for p in params)
        cur.execute(_to_sqlite_sql(sql), sqlite_params)
        if commit:
            conn.commit()
            return cur.lastrowid
        if one:
            row = cur.fetchone()
            return dict(row) if row is not None else None
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()

def schema_statements():
    """Return individual SQL statements from schema.sql (or SQLITE_SCHEMA fallback)
    adapted for the active backend (MySQL or SQLite)."""
    schema_file = os.path.join(HERE, 'schema.sql')
    if os.path.exists(schema_file):
        with open(schema_file, encoding='utf-8') as f:
            raw = f.read()
    else:
        raw = SQLITE_SCHEMA

    # Strip SQL line comments
    cleaned = '\n'.join(
        line for line in raw.splitlines()
        if not line.strip().startswith('--')
    )

    stmts = [s.strip() for s in cleaned.split(';') if s.strip()]

    # If running on SQLite, convert MySQL syntax to SQLite syntax
    if backend() == 'sqlite':
        converted = []
        for s in stmts:
            if s.upper().startswith(('CREATE DATABASE', 'USE ', 'SET ')):
                continue
            s = re.sub(r'\bINT\s+AUTO_INCREMENT\s+PRIMARY\s+KEY\b', 'INTEGER PRIMARY KEY AUTOINCREMENT', s, flags=re.I)
            s = re.sub(r'\bAUTO_INCREMENT\b', 'AUTOINCREMENT', s, flags=re.I)
            s = re.sub(r'\bENGINE\s*=\s*\w+', '', s, flags=re.I)
            converted.append(s)
        return converted

    return stmts
