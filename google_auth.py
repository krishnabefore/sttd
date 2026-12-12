"""Sign in with Google (OAuth 2.0 authorization-code flow, standard library only)."""
import json
import os
import re
import secrets
from datetime import datetime
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from flask import Blueprint, current_app, redirect, request, session, url_for

from accounts import create_user, safe_next, start_session
from db import query

bp = Blueprint('google_auth', __name__)

AUTH_URL = 'https://accounts.google.com/o/oauth2/v2/auth'
TOKEN_URL = 'https://oauth2.googleapis.com/token'
USERINFO_URL = 'https://openidconnect.googleapis.com/v1/userinfo'


def _configured():
    return bool(os.getenv('GOOGLE_CLIENT_ID') and os.getenv('GOOGLE_CLIENT_SECRET'))


def _redirect_uri():
    fixed = os.getenv('GOOGLE_REDIRECT_URI')
    if fixed:
        return fixed
    host = request.host
    scheme = 'http' if host.startswith(('localhost', '127.0.0.1')) else 'https'
    return '%s://%s/auth/google/callback' % (scheme, host)


def _fail(message, status=400):
    return message + ' <a href="/login">Back to login</a>', status


def _request_json(req):
    with urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode('utf-8'))


def _ensure_table():
    query('CREATE TABLE IF NOT EXISTS google_logins ('
          'email VARCHAR(255) NOT NULL PRIMARY KEY, '
          'user_id INT NOT NULL, '
          'created_at VARCHAR(19) NOT NULL)', (), commit=True)


def _user_for_email(email):
    """The user_id linked to this Google email; creates a new account the first time."""
    _ensure_table()
    row = query('SELECT user_id FROM google_logins WHERE email=%s', (email,), one=True)
    if row:
        return row['user_id']
    base = re.sub(r'[^a-z0-9_]', '_', email.split('@')[0].lower()).strip('_')[:20] or 'user'
    if len(base) < 3:
        base += '_user'
    name = base
    for _ in range(20):
        if not query('SELECT user_id FROM users WHERE username=%s', (name,), one=True):
            break
        name = '%s_%s' % (base, secrets.token_hex(2))
    user_id = create_user(name, secrets.token_urlsafe(32))   # random password: Google is the login
    query('INSERT INTO google_logins (email, user_id, created_at) VALUES (%s, %s, %s)',
          (email, user_id, datetime.now().strftime('%Y-%m-%d %H:%M:%S')), commit=True)
    return user_id


@bp.route('/auth/google')
def google_start():
    if not _configured():
        return _fail('Google sign-in is not set up on this server.', 503)
    state = secrets.token_urlsafe(24)
    session['google_state'] = state
    session['google_next'] = safe_next(request.args.get('next')) or ''
    params = {
        'client_id': os.environ['GOOGLE_CLIENT_ID'],
        'redirect_uri': _redirect_uri(),
        'response_type': 'code',
        'scope': 'openid email profile',
        'state': state,
        'prompt': 'select_account',
    }
    return redirect(AUTH_URL + '?' + urlencode(params))


@bp.route('/auth/google/callback')
def google_callback():
    expected = session.pop('google_state', None)
    next_url = session.pop('google_next', '')
    if request.args.get('error'):
        return _fail('Google sign-in was cancelled.')
    if not expected or not secrets.compare_digest(request.args.get('state', ''), expected):
        return _fail('The sign-in session expired. Please try again.')
    code = request.args.get('code')
    if not code:
        return _fail('Google did not send a sign-in code.')
    try:
        body = urlencode({
            'code': code,
            'client_id': os.environ['GOOGLE_CLIENT_ID'],
            'client_secret': os.environ['GOOGLE_CLIENT_SECRET'],
            'redirect_uri': _redirect_uri(),
            'grant_type': 'authorization_code',
        }).encode('utf-8')
        token = _request_json(Request(TOKEN_URL, data=body, headers={
            'Content-Type': 'application/x-www-form-urlencoded'}))
        info = _request_json(Request(USERINFO_URL, headers={
            'Authorization': 'Bearer ' + token['access_token']}))
    except (URLError, ValueError, KeyError):
        current_app.logger.exception('Google sign-in failed')
        return _fail('Could not complete Google sign-in. Please try again.', 502)
    email = str(info.get('email') or '').strip().lower()
    if not email or info.get('email_verified') is not True:
        return _fail('Your Google account has no verified email address.')
    try:
        user_id = _user_for_email(email)
    except Exception:
        current_app.logger.exception('Could not create the Google user')
        return _fail('Could not create your account. Please try again.', 500)
    start_session(user_id)
    return redirect(next_url or url_for('accounts.account'))
