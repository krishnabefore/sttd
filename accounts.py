"""Accounts: sign up, log in, and private roadmaps (a Flask blueprint).

  GET/POST /signup     make an account
  GET/POST /login      log in (optional ?next=/some/page)
  POST     /logout     log out
  GET      /account    your roadmaps
  POST     /account/password   change your password
  POST     /account/delete     delete your account and its roadmaps

How it fits with the rest of CogniPath
  * Accounts are optional. Without one, everything works as before: a roadmap is reached by its own link.
  * A roadmap made while logged in belongs to that account (a row in `path_owners`). Only its owner can open the
    roadmap, its dashboard, and record attempts on it. Everybody else gets "not found".
  * Roadmaps with no owner (made before accounts, or while logged out) stay open to anyone with the link.
    Give one an owner from the terminal:  python accounts.py claim <username> <path_id> [<path_id> ...]
  * STUDYPATH_REQUIRE_LOGIN=1 is the setting for a public server: making a roadmap needs an account and
    roadmaps without an owner are closed to everybody.

Passwords are stored only as salted hashes. The two tables are created automatically on first use from schema.sql.
Cross-site form posts are already refused for every route by hardening.py, which also covers login and logout."""
import hashlib
import logging
import os
import re
import secrets
import sys
import threading
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta

from flask import (Blueprint, abort, g, has_request_context, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from db import query, schema_statements
from hardening import client_ip

log = logging.getLogger(__name__)
bp = Blueprint('accounts', __name__)

HERE = os.path.dirname(os.path.abspath(__file__))
SECRET_FILE = os.path.join(HERE, '.studypath_secret')
USERNAME_RE = re.compile(r'^[a-z0-9_]{3,30}$')
MIN_PASSWORD, MAX_PASSWORD = 8, 128
COMMON_PASSWORDS = {'password', '12345678', '123456789', '1234567890', 'qwertyui', 'qwerty123', 'password1',
                    'iloveyou', 'abcd1234', '11111111', 'studypath'}
MAX_FAILURES, FAILURE_WINDOW = 8, 600          # failed logins allowed per 10 minutes, per address and per username
HASH_METHOD = 'pbkdf2:sha256'
_DUMMY_HASH = generate_password_hash('not-a-real-password', method=HASH_METHOD)

_lock = threading.Lock()
_ready = False
_failures = defaultdict(deque)


# ---------------------------------------------------------------- settings and setup

def _flag(name):
    return os.environ.get(name, '').strip().lower() in ('1', 'true', 'yes', 'on')


def require_login():
    return _flag('STUDYPATH_REQUIRE_LOGIN')


def persistent_secret():
    """A secret key that survives restarts, so logins are not lost every time the app restarts.
    STUDYPATH_SECRET_KEY wins; otherwise a random key is kept in the file .studypath_secret."""
    env = os.environ.get('STUDYPATH_SECRET_KEY')
    if env:
        return env
    try:
        with open(SECRET_FILE, encoding='ascii') as f:
            key = f.read().strip()
        if len(key) >= 32:
            return key
    except OSError:
        pass
    key = secrets.token_hex(32)
    try:
        with open(SECRET_FILE, 'w', encoding='ascii') as f:
            f.write(key)
        try:
            os.chmod(SECRET_FILE, 0o600)
        except OSError:
            pass
    except OSError:
        log.warning('could not save %s, so logins will not survive a restart', SECRET_FILE)
    return key


def ensure_tables():
    """Create the users and path_owners tables from schema.sql if they are not there yet."""
    global _ready
    if _ready:
        return
    with _lock:
        if _ready:
            return
        for stmt in schema_statements():
            if re.match(r'CREATE TABLE IF NOT EXISTS (users|path_owners)\b', stmt):
                query(stmt, commit=True)
        _ready = True


def init_app(app):
    """Call once from app.py after hardening.init_app(app)."""
    app.secret_key = persistent_secret()
    app.config.update(SESSION_COOKIE_SAMESITE='Lax', SESSION_COOKIE_HTTPONLY=True,
                      SESSION_COOKIE_SECURE=_flag('STUDYPATH_SECURE_COOKIES'),
                      PERMANENT_SESSION_LIFETIME=timedelta(days=30))
    app.register_blueprint(bp)
    from google_auth import bp as _google_bp
    app.register_blueprint(_google_bp)

    @app.context_processor
    def inject_user():
        return {'current_user': current_user() if has_request_context() else None,
                'accounts_required': require_login()}

    @app.before_request
    def gate_roadmap_creation():
        if require_login() and request.endpoint == 'planner.start' and not current_user():
            return redirect(url_for('accounts.login', next=url_for('planner.start')))
        return None


# ---------------------------------------------------------------- validation (pure)

def clean_username(raw):
    """The username in its stored form (lower case), or None when it is not allowed."""
    name = str(raw or '').strip().lower()
    return name if USERNAME_RE.match(name) else None


def password_problem(password, username=''):
    """A sentence saying what is wrong with a new password, or None when it is fine."""
    if len(password) < MIN_PASSWORD:
        return f'Use at least {MIN_PASSWORD} characters for the password.'
    if len(password) > MAX_PASSWORD:
        return f'The password can have at most {MAX_PASSWORD} characters.'
    if password.lower() in COMMON_PASSWORDS or (username and password.lower() == username):
        return 'That password is too easy to guess. Pick something less common.'
    if len(set(password)) < 3:
        return 'That password is too easy to guess. Pick something less common.'
    return None


def safe_next(raw):
    """A same-site path to go to after logging in, or None. Never an address on another website."""
    text = str(raw or '')
    if text.startswith('/') and not text.startswith('//') and '\\' not in text and '\n' not in text \
            and '\r' not in text and len(text) <= 300:
        return text
    return None


# ---------------------------------------------------------------- login throttling

def _recent(key, now):
    q = _failures[key]
    while q and now - q[0] > FAILURE_WINDOW:
        q.popleft()
    return q


def throttled(ip, username):
    now = time.monotonic()
    with _lock:
        return len(_recent(('ip', ip), now)) >= MAX_FAILURES or len(_recent(('user', username), now)) >= MAX_FAILURES


def note_failure(ip, username):
    now = time.monotonic()
    with _lock:
        _recent(('ip', ip), now).append(now)
        _recent(('user', username), now).append(now)
        if len(_failures) > 5000:                      # forget visitors who went away
            for key in [k for k, v in _failures.items() if not v or now - v[-1] > FAILURE_WINDOW]:
                _failures.pop(key, None)


def forget_failures(username):
    with _lock:
        _failures.pop(('user', username), None)


def reset_throttle():
    with _lock:
        _failures.clear()


# ---------------------------------------------------------------- users and ownership

def current_user():
    """The logged-in user as a dict (user_id, username), or None."""
    if not has_request_context():
        return None
    if 'studypath_user' in g.__dict__:
        return g.studypath_user
    user = None
    uid = session.get('uid')
    if uid:
        try:
            ensure_tables()
            row = query('SELECT user_id, username, password_hash FROM users WHERE user_id=%s', (uid,), one=True)
            if row and session.get('pw') == _fingerprint(row['password_hash']):
                user = {'user_id': row['user_id'], 'username': row['username']}
        except Exception:
            log.exception('could not load the logged-in user')
        if not user:
            session.pop('uid', None)
    g.studypath_user = user
    return user


def attach_path(path_id):
    """Make a brand-new roadmap private to the logged-in user. Does nothing when nobody is logged in."""
    user = current_user()
    if not user:
        return False
    try:
        query('INSERT INTO path_owners (path_id, user_id) VALUES (%s, %s)', (path_id, user['user_id']), commit=True)
        return True
    except Exception:
        log.exception('could not attach roadmap %s to user %s', path_id, user['user_id'])
        return False


def can_access(path_id):
    """May this visitor open this roadmap (and record attempts on it)?"""
    if not has_request_context():
        return True
    try:
        ensure_tables()
        row = query('SELECT user_id FROM path_owners WHERE path_id=%s', (path_id,), one=True)
    except Exception:
        log.exception('could not check who owns roadmap %s', path_id)
        return not require_login()
    if row is None:
        return not require_login()
    uid = session.get('uid')
    user = current_user()
    return bool(user) and int(user['user_id']) == int(row['user_id'])


def create_user(username, password):
    """Insert a user and return the new user_id. Raises ValueError('taken') if the name is in use."""
    ensure_tables()
    if query('SELECT user_id FROM users WHERE username=%s', (username,), one=True):
        raise ValueError('taken')
    try:
        return query('INSERT INTO users (username, password_hash, created_at) VALUES (%s, %s, %s)',
                     (username, generate_password_hash(password, method=HASH_METHOD),
                      datetime.now().strftime('%Y-%m-%d %H:%M:%S')), commit=True)
    except Exception as e:                              # two people picking the same name at once
        if query('SELECT user_id FROM users WHERE username=%s', (username,), one=True):
            raise ValueError('taken') from e
        raise


def check_login(username, password):
    """The user row if the password is right, otherwise None. Takes about the same time either way."""
    ensure_tables()
    user = query('SELECT user_id, username, password_hash FROM users WHERE username=%s', (username,), one=True)
    ok = check_password_hash(user['password_hash'] if user else _DUMMY_HASH, password)
    return user if (user and ok) else None


def start_session(user_id):
    session.clear()                                     # a fresh session on every login
    session['uid'] = int(user_id)
    session['pw'] = _fingerprint(_hash_for(user_id))
    session.permanent = True
    g.__dict__.pop('studypath_user', None)


# ---------------------------------------------------------------- pages

def _form_context(error=None, username=''):
    return {'error': error, 'username': username, 'next': safe_next(request.values.get('next')),
            'min_password': MIN_PASSWORD}


@bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'GET':
        return render_template('signup.html', **_form_context())
    raw_name = request.form.get('username', '')
    password = request.form.get('password', '')
    name = clean_username(raw_name)
    error = None
    if not name:
        error = 'Choose a username of 3 to 30 characters: letters, numbers and underscores only.'
    else:
        error = password_problem(password, name)
    if not error and password != request.form.get('confirm', ''):
        error = 'The two passwords are not the same.'
    if not error:
        try:
            user_id = create_user(name, password)
        except ValueError:
            error = 'That username is taken. Try another one.'
        else:
            start_session(user_id)
            return redirect(safe_next(request.form.get('next')) or url_for('accounts.account'))
    return render_template('signup.html', **_form_context(error, str(raw_name)[:40])), 400


@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html', **_form_context())
    raw_name = request.form.get('username', '')
    name = clean_username(raw_name) or str(raw_name).strip().lower()[:40]
    ip = client_ip()  # real visitor address, also behind a proxy
    if throttled(ip, name):
        return render_template('login.html', **_form_context(
            'Too many failed tries. Wait ten minutes and try again.', str(raw_name)[:40])), 429
    user = check_login(name, request.form.get('password', ''))
    if not user:
        note_failure(ip, name)
        return render_template('login.html', **_form_context(
            'Wrong username or password.', str(raw_name)[:40])), 400
    forget_failures(name)
    start_session(user['user_id'])
    return redirect(safe_next(request.form.get('next')) or url_for('accounts.account'))


@bp.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return redirect(url_for('index'))


@bp.route('/account')
def account():
    user = current_user()
    if not user:
        return redirect(url_for('accounts.login', next=url_for('accounts.account')))
    paths = query('SELECT p.path_id, p.name, p.track, p.level, p.language, p.deadline_days, p.created_at '
                  'FROM paths p JOIN path_owners o ON o.path_id = p.path_id WHERE o.user_id=%s '
                  'ORDER BY p.path_id DESC', (user['user_id'],))
    return render_template('account.html', user=user, paths=paths)


# ---------------------------------------------------------------- password change, account deletion, terminal reset

def _fingerprint(password_hash):
    """A short value tied to the current password. Every login remembers it, so a new password ends all other logins."""
    return hashlib.sha256(str(password_hash).encode('utf-8')).hexdigest()[:24]


def _hash_for(user_id):
    row = query('SELECT password_hash FROM users WHERE user_id=%s', (user_id,), one=True)
    return row['password_hash'] if row else ''


def set_password(user_id, new_password):
    query('UPDATE users SET password_hash=%s WHERE user_id=%s',
          (generate_password_hash(new_password, method=HASH_METHOD), user_id), commit=True)


def delete_account(user_id):
    """Delete a user and every roadmap they own, with its attempts and notes. Roadmaps nobody owns are left alone."""
    ensure_tables()
    owned = [r['path_id'] for r in query('SELECT path_id FROM path_owners WHERE user_id=%s', (user_id,))]
    for path_id in owned:
        query('DELETE FROM paths WHERE path_id=%s', (path_id,), commit=True)
    query('DELETE FROM users WHERE user_id=%s', (user_id,), commit=True)


def _account_page(user, message=None, error=None, status=200):
    paths = query('SELECT p.path_id, p.name, p.track, p.level, p.language, p.deadline_days, p.created_at '
                  'FROM paths p JOIN path_owners o ON o.path_id = p.path_id WHERE o.user_id=%s '
                  'ORDER BY p.path_id DESC', (user['user_id'],))
    return render_template('account.html', user=user, paths=paths, message=message, error=error), status


def _recheck_password(user):
    """Check the 'current password' field. Returns (sentence, status) when it is not accepted, else None."""
    ip = client_ip()  # password check
    name = user['username']
    if throttled(ip, name):
        return 'Too many failed tries. Wait ten minutes and try again.', 429
    if not check_login(name, request.form.get('current', '')):
        note_failure(ip, name)
        return 'That is not your current password.', 400
    return None


@bp.route('/account/password', methods=['POST'])
def change_password():
    user = current_user()
    if not user:
        return redirect(url_for('accounts.login', next=url_for('accounts.account')))
    refused = _recheck_password(user)
    if refused:
        return _account_page(user, error=refused[0], status=refused[1])
    new = request.form.get('password', '')
    problem = password_problem(new, user['username'])
    if not problem and new != request.form.get('confirm', ''):
        problem = 'The two new passwords are not the same.'
    if not problem and new == request.form.get('current', ''):
        problem = 'Pick a password that is different from the current one.'
    if problem:
        return _account_page(user, error=problem, status=400)
    set_password(user['user_id'], new)
    forget_failures(user['username'])
    start_session(user['user_id'])
    return _account_page(current_user(), message='Your password was changed. Every other login was ended.')


@bp.route('/account/delete', methods=['POST'])
def delete_my_account():
    user = current_user()
    if not user:
        return redirect(url_for('accounts.login', next=url_for('accounts.account')))
    refused = _recheck_password(user)
    if refused:
        return _account_page(user, error=refused[0], status=refused[1])
    if request.form.get('sure') != 'yes':
        return _account_page(user, error='Tick the box to confirm that you want to delete your account.', status=400)
    delete_account(user['user_id'])
    session.clear()
    g.__dict__.pop('studypath_user', None)
    return redirect(url_for('index'))


def passwd_command(username):
    """python accounts.py passwd <username>: set a new password from the terminal, for a forgotten one."""
    import getpass
    ensure_tables()
    name = clean_username(username) or ''
    user = query('SELECT user_id FROM users WHERE username=%s', (name,), one=True)
    if not user:
        print(f'There is no user called {username!r}.')
        return 1
    first = getpass.getpass('New password: ')
    problem = password_problem(first, name)
    if problem:
        print(problem)
        return 1
    if first != getpass.getpass('Type it again: '):
        print('The two passwords are not the same.')
        return 1
    set_password(user['user_id'], first)
    print(f'Password changed for {name}. Anyone logged in as {name} has been logged out.')
    return 0


# ---------------------------------------------------------------- terminal: give an old roadmap an owner

def claim(username, path_ids):
    """Give roadmaps that have no owner to a user. Returns a list of (path_id, message)."""
    ensure_tables()
    user = query('SELECT user_id FROM users WHERE username=%s', (clean_username(username) or '',), one=True)
    if not user:
        raise SystemExit(f'There is no user called {username!r}. Sign up in the browser first.')
    results = []
    for pid in path_ids:
        if not query('SELECT path_id FROM paths WHERE path_id=%s', (pid,), one=True):
            results.append((pid, 'no such roadmap'))
        elif query('SELECT user_id FROM path_owners WHERE path_id=%s', (pid,), one=True):
            results.append((pid, 'already has an owner, left alone'))
        else:
            query('INSERT INTO path_owners (path_id, user_id) VALUES (%s, %s)', (pid, user['user_id']), commit=True)
            results.append((pid, 'now yours'))
    return results


def main(argv):
    if len(argv) >= 4 and argv[1] == 'claim' and all(a.isdigit() for a in argv[3:]):
        for pid, message in claim(argv[2], [int(a) for a in argv[3:]]):
            print(f'roadmap {pid}: {message}')
        return 0
    if len(argv) == 3 and argv[1] == 'passwd':
        return passwd_command(argv[2])
    print('Usage:  python accounts.py claim <username> <path_id> [<path_id> ...]\n'
          '        python accounts.py passwd <username>')
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
