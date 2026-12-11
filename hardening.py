"""Basic hardening for StudyPath, switched on with one line in app.py:  hardening.init_app(app)

  * secret key         from STUDYPATH_SECRET_KEY, otherwise a random one for this run
  * same-origin check  a browser page on another website cannot make POST requests to this app
                       (this protects /run, /submit, the wizard and the quiz without needing tokens)
  * security headers   nosniff, no framing, a Content-Security-Policy, a strict referrer policy
  * size limit         request bodies over 1 MB are refused
  * run switch         STUDYPATH_DISABLE_RUN=1 turns off running learner code (run, examples, submit)
  * debug mode         off unless STUDYPATH_DEBUG=1 (Flask's debugger lets anyone who can reach it run code)

Settings (environment variables, all optional)
  STUDYPATH_SECRET_KEY        a long random string; set it if you ever add logins or sessions
  STUDYPATH_ALLOWED_ORIGINS   extra sites allowed to post, comma separated, e.g. https://study.example.com
  STUDYPATH_DISABLE_RUN       1 to switch code running off
  STUDYPATH_DEBUG             1 for Flask debug mode on your own computer"""
import os
import re
import secrets
from urllib.parse import urlparse

from flask import jsonify, request

MAX_BODY_BYTES = 1024 * 1024
UNSAFE_METHODS = {'POST', 'PUT', 'PATCH', 'DELETE'}
RUN_PATH = re.compile(r'^/api/problems/[^/]+/(run|samples|submit)$')

CSP = '; '.join([
    "default-src 'self'",
    "script-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com",
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdnjs.cloudflare.com",
    "font-src https://fonts.gstatic.com",
    "img-src 'self' data:",
    "connect-src 'self'",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "frame-ancestors 'none'",
])


def _flag(name):
    return os.environ.get(name, '').strip().lower() in ('1', 'true', 'yes', 'on')


def debug_enabled():
    return _flag('STUDYPATH_DEBUG')


def run_disabled():
    return _flag('STUDYPATH_DISABLE_RUN')


def secret_key():
    return os.environ.get('STUDYPATH_SECRET_KEY') or secrets.token_hex(32)


def allowed_hosts():
    """The hosts a POST may come from, besides the one it was sent to."""
    extra = os.environ.get('STUDYPATH_ALLOWED_ORIGINS', '')
    return {urlparse(x.strip()).netloc for x in extra.split(',') if x.strip()}


def same_origin(request_host, origin=None, referer=None, fetch_site=None):
    """True when a state-changing request looks like it came from this site's own pages."""
    if fetch_site == 'cross-site':
        return False
    allowed = {request_host} | allowed_hosts()
    for header in (origin, referer):
        if header is None:
            continue
        if header == 'null':
            return False
        return urlparse(header).netloc in allowed
    return True                      # no Origin or Referer: not a browser form or fetch, e.g. a script or test


def _refuse(message, status):
    if request.path.startswith('/api/'):
        return jsonify(error=message), status
    return message, status, {'Content-Type': 'text/plain; charset=utf-8'}


def init_app(app):
    app.secret_key = secret_key()
    app.config['MAX_CONTENT_LENGTH'] = MAX_BODY_BYTES

    @app.before_request
    def guard():
        if request.method in UNSAFE_METHODS:
            if not same_origin(request.host, request.headers.get('Origin'), request.headers.get('Referer'),
                               request.headers.get('Sec-Fetch-Site')):
                return _refuse('This request came from another website, so it was refused.', 403)
            if run_disabled() and RUN_PATH.match(request.path):
                return _refuse('Running code is switched off on this server.', 503)
        return None

    @app.after_request
    def add_headers(response):
        response.headers.setdefault('X-Content-Type-Options', 'nosniff')
        response.headers.setdefault('X-Frame-Options', 'DENY')
        response.headers.setdefault('Referrer-Policy', 'strict-origin-when-cross-origin')
        response.headers.setdefault('Permissions-Policy', 'camera=(), microphone=(), geolocation=()')
        response.headers.setdefault('Content-Security-Policy', CSP)
        if request.is_secure:
            response.headers.setdefault('Strict-Transport-Security', 'max-age=31536000')
        if request.path.startswith('/api/'):
            response.headers['Cache-Control'] = 'no-store'
        return response


def client_ip():
    """The visitor's address, used for login throttling and run limits.

    Behind a hosting company's load balancer, request.remote_addr is the balancer, the same for every visitor.
    Set STUDYPATH_CLIENT_IP_HEADER to the header the host fills in with the real address (PythonAnywhere: X-Real-IP).
    Only set it when the host really overwrites that header, because a visitor could otherwise invent it.
    X-Forwarded-For is also understood: the last entry is the one the host's own proxy added."""
    header = os.environ.get('STUDYPATH_CLIENT_IP_HEADER', '').strip()
    if header:
        value = request.headers.get(header, '')
        if header.lower() == 'x-forwarded-for':
            value = value.split(',')[-1]
        value = value.strip()[:64]
        if value:
            return value
    return request.remote_addr or 'unknown'
